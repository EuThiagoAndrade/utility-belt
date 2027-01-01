"""Lista de exclusões do Restic: conferência antes do backup e modelo padrão.

Quem decide o que fica de fora é o próprio Restic: a origem passa por um
``backup --dry-run`` em um repositório temporário e o resultado é comparado com
os arquivos que o Git conhece. O repositório e a senha reais não são usados.
"""

from __future__ import annotations

import json
import os
import secrets
import stat
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path

from utility_belt.config import get_config_dir

TEMPLATE_FILE = Path(__file__).parent / "data" / "restic_excludes.txt"

_MAX_LISTED = 20
# Muitos padrões deixam o filtro do Restic mais lento do que ler os arquivos.
_MAX_PRUNE_PATTERNS = 2000
# Caracteres que o Restic interpretaria como padrão ou variável de ambiente.
_PATTERN_CHARS = set("*?[]$!\n\r") | ({"\\"} if os.sep == "/" else set())


class ExclusionCheckError(Exception):
    """A conferência não pôde ser feita."""


@dataclass
class ExclusionReport:
    """Arquivos que a lista deixaria de fora, por repositório Git."""

    excluded: dict[str, list[str]] = field(default_factory=dict)
    unchecked: list[str] = field(default_factory=list)


@dataclass
class _GitFiles:
    wanted: list[str]
    untracked: list[str]


def _run(cmd: list[str], env: dict[str, str]) -> subprocess.CompletedProcess[bytes]:
    return subprocess.run(cmd, env=env, stdin=subprocess.DEVNULL, capture_output=True)


def _last_line(stderr: bytes) -> str:
    lines = stderr.decode("utf-8", "replace").strip().splitlines()
    return lines[-1] if lines else "sem detalhes"


def _is_link(entry: os.DirEntry[str]) -> bool:
    """Links e junções não são percorridos, como no Restic."""
    if entry.is_symlink():
        return True
    if os.name != "nt":
        return False
    return entry.stat(follow_symlinks=False).st_reparse_tag == stat.IO_REPARSE_TAG_MOUNT_POINT


def _is_git_marker(entry: os.DirEntry[str]) -> bool:
    """Distingue um repositório de um '.git' vazio, como o do cache do uv."""
    try:
        if entry.is_dir():
            return os.path.isfile(os.path.join(entry.path, "HEAD"))
        with open(entry.path, "rb") as marker:
            return marker.read(7) == b"gitdir:"
    except OSError:
        return False


def _find_repositories(source: str) -> list[str]:
    found, pending = [], [source]
    while pending:
        folder = pending.pop()
        try:
            with os.scandir(folder) as entries:
                for entry in entries:
                    if entry.name == ".git":
                        if _is_git_marker(entry):
                            found.append(folder)
                    elif entry.is_dir(follow_symlinks=False) and not _is_link(entry):
                        pending.append(entry.path)
        except OSError:
            # O próprio backup relata pastas sem acesso (código 3).
            continue
    return found


def _git_files(repository: str) -> _GitFiles:
    """Lê versionados, novos e não versionados. Uma pasta inteira não versionada vira um só item."""
    env = {k: v for k, v in os.environ.items() if k not in {"GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"}}

    def ls_files(*args: str) -> list[str]:
        result = _run(["git", "-c", "core.fsmonitor=false", "-C", repository, "ls-files", "-z", *args], env)
        if result.returncode != 0:
            raise ExclusionCheckError(_last_line(result.stderr))
        return [name for name in os.fsdecode(result.stdout).split("\0") if name]

    tracked = ls_files()
    # Arquivo novo ao lado de versionados conta; pasta toda nova ("env/") não.
    new = [n for n in ls_files("--others", "--exclude-standard", "--directory") if not n.endswith("/")]
    wanted = tracked + new
    keep = set(new)
    return _GitFiles(wanted, [n for n in ls_files("--others", "--directory") if n not in keep])


def _prune_patterns(source: str, repositories: dict[str, _GitFiles]) -> list[str]:
    """Caminhos que não interessam à conferência, para o Restic não precisar lê-los."""
    open_folders: set[str] = set()
    for repository in repositories:
        folder = repository
        while folder not in open_folders:
            open_folders.add(folder)
            if folder == source:
                break
            folder = os.path.dirname(folder)

    folders: list[str] = []
    files: list[str] = []

    def expand(folder: str) -> None:
        """Exclui os filhos de uma pasta que só interessa por conter um repositório."""
        with os.scandir(folder) as entries:
            for entry in entries:
                if entry.path in repositories:
                    continue
                if entry.path in open_folders:
                    expand(entry.path)
                else:
                    (folders if entry.is_dir(follow_symlinks=False) else files).append(entry.path)

    if source not in repositories:
        expand(source)
    for repository, content in repositories.items():
        folders.append(os.path.join(repository, ".git"))
        for name in content.untracked:
            path = os.path.normpath(os.path.join(repository, name))
            if path in repositories:
                continue
            if path in open_folders:
                expand(path)
            else:
                (folders if name.endswith("/") else files).append(path)

    def is_literal(path: str) -> bool:
        try:
            path.encode("utf-8")
        except UnicodeEncodeError:
            return False
        return path == path.strip() and not _PATTERN_CHARS & set(path)

    # Omitir um caminho só deixa a conferência mais lenta, nunca errada.
    return [path for path in folders + files if is_literal(path)][:_MAX_PRUNE_PATTERNS]


def _item_key(path: str) -> str:
    """Chave comparável ao caminho que o Restic informa ('C:\\a' vira '/C/a')."""
    drive, rest = os.path.splitdrive(path)
    if drive:
        path = "/" + drive.rstrip(":") + rest
    return os.path.normcase(path)


def _simulate(restic: list[str], env: dict[str, str], source: str, exclude_files: list[str]) -> tuple[set[str], set[str]]:
    """Retorna os itens que o Restic copiaria e os que ele não conseguiu ler."""
    cmd = [*restic, "backup", source, "--dry-run", "--json", "-vv"]
    for exclude_file in exclude_files:
        cmd += ["--exclude-file", exclude_file]
    result = _run(cmd, env)
    if result.returncode not in (0, 3):
        raise ExclusionCheckError(_last_line(result.stderr))

    included: set[str] = set()
    unreadable: set[str] = set()
    for line in result.stdout.splitlines() + result.stderr.splitlines():
        try:
            data = json.loads(line)
        except ValueError:
            continue
        if not isinstance(data, dict) or not data.get("item"):
            continue
        if data.get("message_type") == "verbose_status":
            included.add(os.path.normcase(data["item"]))
        elif data.get("message_type") == "error":
            unreadable.add(_item_key(data["item"]))
    return included, unreadable


def find_excluded_files(source: str | Path, exclude_file: str | Path) -> ExclusionReport:
    """Lista arquivos conhecidos pelo Git que a lista de exclusões deixaria fora do backup.

    Links simbólicos e submódulos não iniciados não são conferidos.
    """
    source = os.path.abspath(source)
    report = ExclusionReport()
    env = {k: v for k, v in os.environ.items() if not k.startswith("RESTIC_")}
    env["RESTIC_PASSWORD"] = secrets.token_hex(16)

    try:
        with (
            tempfile.TemporaryDirectory(prefix="belt-restic-", ignore_cleanup_errors=True) as temp,
            ThreadPoolExecutor(8) as pool,
        ):
            restic = ["restic", "-r", os.path.join(temp, "repo"), "--no-cache"]
            init = pool.submit(_run, [*restic, "init"], env)

            paths = _find_repositories(source)
            pending = {path: pool.submit(_git_files, path) for path in paths}
            repositories: dict[str, _GitFiles] = {}
            for path, future in pending.items():
                try:
                    repositories[path] = future.result()
                except ExclusionCheckError as error:
                    report.unchecked.append(f"{path} ({error})")
            if source not in pending:
                # A origem pode ser uma subpasta de um repositório.
                try:
                    content = _git_files(source)
                    if content.wanted:
                        repositories[source] = content
                except ExclusionCheckError:
                    pass
            if not repositories:
                return report

            prune_file = os.path.join(temp, "prune.txt")
            Path(prune_file).write_text("\n".join(_prune_patterns(source, repositories)) + "\n", encoding="utf-8")
            if init.result().returncode != 0:
                raise ExclusionCheckError(_last_line(init.result().stderr))
            included, unreadable = _simulate(restic, env, source, [os.path.abspath(exclude_file), prune_file])
    except OSError as error:
        raise ExclusionCheckError(str(error)) from error

    matched = False
    for repository, content in sorted(repositories.items()):
        missing = []
        for name in content.wanted:
            path = os.path.normpath(os.path.join(repository, name))
            key = _item_key(path)
            if key in included:
                matched = True
            elif key in unreadable:
                report.unchecked.append(f"{path} (sem acesso)")
            elif os.path.isfile(path) and not os.path.islink(path):
                missing.append(name)
        if missing:
            report.excluded[repository] = sorted(missing)
    if included and report.excluded and not matched:
        # Ex.: caminho de rede. Melhor admitir que não conferiu do que acusar tudo.
        if any(not item.endswith(("/", "\\")) for item in included):
            raise ExclusionCheckError("o Restic informou caminhos em formato não reconhecido")
    return report


def format_report(report: ExclusionReport) -> str:
    """Texto do aviso, ou vazio se não houver nada a dizer."""
    lines: list[str] = []
    if report.excluded:
        total = sum(len(names) for names in report.excluded.values())
        lines.append(f"A lista de exclusões deixa fora do backup {total} arquivo(s) de repositórios Git:")
        for repository, names in report.excluded.items():
            lines.append(f"  {repository}")
            lines += [f"    - {name}" for name in names[:_MAX_LISTED]]
            if len(names) > _MAX_LISTED:
                lines.append(f"    ... e mais {len(names) - _MAX_LISTED}")
        lines.append("Se precisar deles, ajuste a lista de exclusões antes do backup.")
    if report.unchecked:
        lines.append("Não foi possível conferir a lista de exclusões em:")
        lines += [f"    - {item}" for item in report.unchecked[:_MAX_LISTED]]
        if len(report.unchecked) > _MAX_LISTED:
            lines.append(f"    ... e mais {len(report.unchecked) - _MAX_LISTED}")
    return "\n".join(lines)


def check_exclude_file(source: str | Path, exclude_file: str | Path | None) -> tuple[str, bool]:
    """Conferência usada pelo menu e pela CLI.

    Retorna o aviso (vazio se não houver) e se ele merece confirmação.
    """
    if not exclude_file:
        return "", False
    if not Path(exclude_file).is_file():
        return f"A lista de exclusões '{exclude_file}' não existe. O backup será feito sem exclusões.", False
    try:
        report = find_excluded_files(source, exclude_file)
    except ExclusionCheckError as error:
        return f"Não foi possível conferir a lista de exclusões: {error}", False
    return format_report(report), bool(report.excluded)


def default_exclude_file() -> Path:
    """Local padrão da lista criada a partir do modelo."""
    return get_config_dir() / "restic_excludes.txt"


def create_from_template(target: Path) -> bool:
    """Cria a lista a partir do modelo. Nunca altera um arquivo existente."""
    target.parent.mkdir(parents=True, exist_ok=True)
    try:
        with target.open("x", encoding="utf-8", newline="\n") as output:
            output.write(TEMPLATE_FILE.read_text(encoding="utf-8"))
    except FileExistsError:
        return False
    return True


def _rules(path: Path) -> list[str]:
    lines = (line.strip() for line in path.read_text(encoding="utf-8-sig", errors="replace").splitlines())
    return [line for line in lines if line and not line.startswith("#")]


def compare_with_template(path: Path) -> str:
    """Descreve as regras diferentes entre a lista do usuário e o modelo."""
    own, template = _rules(path), _rules(TEMPLATE_FILE)
    lines: list[str] = []
    for title, rules in (
        ("Só na sua lista:", [rule for rule in own if rule not in template]),
        ("Só no modelo:", [rule for rule in template if rule not in own]),
    ):
        if rules:
            lines += [title, *(f"    {rule}" for rule in rules)]
    return "\n".join(lines)
