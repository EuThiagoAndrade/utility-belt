"""Invariantes do repositório exigidas pela governança (AGENTS.md e ADR-0001)."""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import tomllib
from collections.abc import Callable
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent


def _env_sem_git() -> dict[str, str]:
    return {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}


@pytest.mark.parametrize("adaptador", ["CLAUDE.md", "GEMINI.md"])
def test_adaptadores_apontam_para_agents(adaptador: str) -> None:
    assert "@AGENTS.md" in (RAIZ / adaptador).read_text(encoding="utf-8")


def test_agents_declara_regra_da_pasta_local() -> None:
    texto = (RAIZ / "AGENTS.md").read_text(encoding="utf-8")
    assert "## Pasta `local/` e descartáveis" in texto
    assert "`local/tmp/`" in texto
    assert "Na dúvida, salve fora de `local/tmp/`." in texto


def test_gitignore_protege_local_e_segredos() -> None:
    linhas = set((RAIZ / ".gitignore").read_text(encoding="utf-8").splitlines())
    for padrao in ["local/", ".local/", ".env", ".env.*", "!.env.example"]:
        assert padrao in linhas, padrao


def test_git_ignora_local_tmp() -> None:
    git = shutil.which("git")
    if not git or not (RAIZ / ".git").exists():
        pytest.skip("fora de um repositório git")
    resultado = subprocess.run(
        [git, "check-ignore", "local/tmp/exemplo.txt"],
        cwd=RAIZ,
        env=_env_sem_git(),
        capture_output=True,
        text=True,
    )
    assert resultado.returncode == 0


def test_documentos_base_da_governanca_existem() -> None:
    for rel in [
        "AGENTS.md",
        "STATE.md",
        "docs/review.md",
        "docs/security.md",
        "docs/lessons.md",
        "docs/revisoes/_modelo.md",
        ".githooks/pre-commit",
        ".githooks/pre-push",
        ".gitleaks.toml",
        "scripts/bootstrap.py",
        "scripts/revisao.py",
    ]:
        assert (RAIZ / rel).is_file(), rel


@pytest.mark.parametrize("hook", [".githooks/pre-commit", ".githooks/pre-push", "scripts/bootstrap.sh"])
def test_scripts_shell_usam_quebra_de_linha_lf(hook: str) -> None:
    assert b"\r\n" not in (RAIZ / hook).read_bytes(), hook


@pytest.mark.parametrize("hook", [".githooks/pre-commit", ".githooks/pre-push", "scripts/bootstrap.sh"])
def test_scripts_shell_sao_versionados_como_executaveis(hook: str) -> None:
    git = shutil.which("git")
    if not git or not (RAIZ / ".git").exists():
        pytest.skip("fora de um repositório git")
    saida = subprocess.run(
        [git, "ls-files", "--stage", "--", hook],
        cwd=RAIZ,
        env=_env_sem_git(),
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    assert saida.startswith("100755 "), f"{hook} deve ser versionado com modo 100755, obtido: {saida!r}"


def test_adrs_tem_status() -> None:
    adrs = sorted((RAIZ / "docs" / "decisions").glob("ADR-*.md"))
    assert adrs
    for adr in adrs:
        assert re.search(r"^\*\*Status:\*\*", adr.read_text(encoding="utf-8"), re.M), adr.name


def _arquivos_versionados() -> list[str]:
    git = shutil.which("git")
    if not git or not (RAIZ / ".git").exists():
        pytest.skip("fora de um repositório git")
    saida = subprocess.run(
        [git, "ls-files", "-z"],
        cwd=RAIZ,
        env=_env_sem_git(),
        capture_output=True,
        check=True,
    )
    return [p for p in saida.stdout.decode("utf-8").split("\0") if p]


def test_nenhum_arquivo_de_ambiente_versionado() -> None:
    proibidos = [
        p
        for p in _arquivos_versionados()
        if Path(p).name.startswith(".env") and Path(p).name != ".env.example"
    ]
    assert proibidos == []


# Montado em partes para o próprio teste não ser barrado pelo hook nem pelo gitleaks.
TOKEN_FICTICIO = "pst" + "_a8Kd93LmQz71XvBn04TyRw65" + "::" + "Zx81PqLm37VbNc92KdJf46Hs"
COM_TOKEN = [
    f"PROTON_PASS_PERSONAL_ACCESS_TOKEN={TOKEN_FICTICIO}",
    f'token: "{TOKEN_FICTICIO}"',
    f"pass-cli login --pat {TOKEN_FICTICIO}",
    TOKEN_FICTICIO,
]
SEM_TOKEN = [
    "formato: pst_<token>::<key>",
    "PROTON_PASS_PERSONAL_ACCESS_TOKEN=pst_xxxx...xxxx::TOKENKEY",
    'SENHA="pass://11 - Dev/utility-belt/SENHA"',
]


def _simular_uv(tmp_path: Path) -> Path:
    simulador = tmp_path / "bin"
    simulador.mkdir(parents=True, exist_ok=True)
    uv_bin = simulador / "uv"
    uv_bin.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8", newline="\n")
    uv_bin.chmod(0o755)
    return simulador


def _commitar_com_o_hook(
    tmp_path: Path,
    conteudo: str | dict[str, bytes],
    hooks: Path = RAIZ / ".githooks",
    antes: Callable | None = None,
) -> subprocess.CompletedProcess:
    """Faz um commit de verdade, num repositório temporário, com os hooks deste repositório."""
    git = shutil.which("git")
    if not git:
        pytest.skip("sem git")
    simulador = _simular_uv(tmp_path)
    ambiente = _env_sem_git()
    ambiente["PATH"] = str(simulador) + os.pathsep + ambiente["PATH"]
    ambiente["GIT_CONFIG_GLOBAL"] = os.devnull
    repo = tmp_path / "repo"
    repo.mkdir()
    if isinstance(conteudo, str):
        conteudo = {"nota.txt": f"{conteudo}\n".encode()}
    for nome, dados in conteudo.items():
        (repo / nome).parent.mkdir(parents=True, exist_ok=True)
        (repo / nome).write_bytes(dados)

    def rodar(*args: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            [git, "-c", "user.name=teste", "-c", "user.email=teste@example.com", *args],
            cwd=repo,
            env=ambiente,
            capture_output=True,
            encoding="utf-8",
        )

    rodar("init", "-q").check_returncode()
    if antes:
        antes(rodar)
    rodar("add", ".").check_returncode()
    return rodar("-c", f"core.hooksPath={hooks.as_posix()}", "commit", "-m", "teste")


def test_hook_bloqueia_arquivo_env_e_aceita_example(tmp_path: Path) -> None:
    bloqueado = _commitar_com_o_hook(tmp_path / "bloqueado", {".env": b"FOO=bar\n"})
    assert bloqueado.returncode != 0
    assert "arquivo de ambiente" in bloqueado.stdout + bloqueado.stderr

    aceito = _commitar_com_o_hook(tmp_path / "aceito", {".env.example": b"FOO=exemplo\n"})
    assert aceito.returncode == 0, aceito.stdout + aceito.stderr


@pytest.mark.parametrize("conteudo", COM_TOKEN)
def test_hook_bloqueia_token_do_proton_pass(tmp_path: Path, conteudo: str) -> None:
    feito = _commitar_com_o_hook(tmp_path, conteudo)
    assert feito.returncode != 0
    assert "possível segredo" in feito.stdout + feito.stderr
    assert TOKEN_FICTICIO not in feito.stdout + feito.stderr


def test_hook_bloqueia_token_no_inicio_de_um_diff_grande(tmp_path: Path) -> None:
    resto = "\n".join(f"linha comum {n} com algum texto" for n in range(20_000))
    feito = _commitar_com_o_hook(tmp_path, f"{TOKEN_FICTICIO}\n{resto}")
    assert feito.returncode != 0
    assert "possível segredo" in feito.stdout + feito.stderr


def test_hook_bloqueia_se_o_diff_nao_puder_ser_lido(tmp_path: Path) -> None:
    hooks = tmp_path / "hooks"
    hooks.mkdir()
    (hooks / "pre-commit").write_text(
        "#!/usr/bin/env bash\n"
        'git() { [[ "$*" == *" -U0 "* ]] && return 128; command git "$@"; }\n'
        "export -f git\n"
        f'exec bash "{(RAIZ / ".githooks" / "pre-commit").as_posix()}"\n',
        encoding="utf-8",
        newline="\n",
    )
    (hooks / "pre-commit").chmod(0o755)
    feito = _commitar_com_o_hook(tmp_path, "texto comum", hooks)
    assert feito.returncode != 0
    assert "a busca por segredos falhou" in feito.stdout + feito.stderr


TEXTO_COM_TOKEN = f"anotação\r\n{TOKEN_FICTICIO}\r\nfim\r\n"
TEXTO_DO_WINDOWS = {
    "utf-16-le com BOM, do `>`": b"\xff\xfe" + TEXTO_COM_TOKEN.encode("utf-16-le"),
    "utf-16-be com BOM": b"\xfe\xff" + TEXTO_COM_TOKEN.encode("utf-16-be"),
    "utf-16-le sem BOM": TEXTO_COM_TOKEN.encode("utf-16-le"),
    "utf-16-be sem BOM": TEXTO_COM_TOKEN.encode("utf-16-be"),
    "utf-16-le no fim de um arquivo em UTF-8, do `>>`": b"linha comum\n" * 1000
    + TEXTO_COM_TOKEN.encode("utf-16-le"),
}


@pytest.mark.parametrize("dados", TEXTO_DO_WINDOWS.values(), ids=TEXTO_DO_WINDOWS.keys())
def test_hook_bloqueia_segredo_em_texto_do_windows(tmp_path: Path, dados: bytes) -> None:
    feito = _commitar_com_o_hook(tmp_path, {"nota.txt": dados})
    assert feito.returncode != 0
    assert "possível segredo" in feito.stdout + feito.stderr
    assert TOKEN_FICTICIO not in feito.stdout + feito.stderr


def test_hook_ignora_textconv_configurado(tmp_path: Path) -> None:
    feito = _commitar_com_o_hook(
        tmp_path,
        {".gitattributes": b"*.dat diff=resumo\n", "nota.dat": TOKEN_FICTICIO.encode("utf-16")},
        antes=lambda git: git("config", "diff.resumo.textconv", "true").check_returncode(),
    )
    assert feito.returncode != 0
    assert "possível segredo" in feito.stdout + feito.stderr


def test_hook_examina_link_que_vira_arquivo(tmp_path: Path) -> None:
    def commitar_link(git):
        destino = git("hash-object", "-w", "destino.txt").stdout.strip()
        git("update-index", "--add", "--cacheinfo", f"120000,{destino},nota.txt").check_returncode()
        git("commit", "-m", "link").check_returncode()
        git("config", "core.symlinks", "true").check_returncode()

    feito = _commitar_com_o_hook(
        tmp_path,
        {"destino.txt": b"outro.txt", "nota.txt": TOKEN_FICTICIO.encode("utf-16")},
        antes=commitar_link,
    )
    assert feito.returncode != 0
    assert "possível segredo" in feito.stdout + feito.stderr


def test_hook_aceita_utf16_sem_segredo_e_os_binarios_versionados(tmp_path: Path) -> None:
    binarios = [
        p for p in _arquivos_versionados() if Path(p).suffix.lower() in {".pdf", ".gif"}
    ]
    assert binarios
    tudo = b"\n".join((RAIZ / p).read_bytes() for p in binarios)
    mega = 1024 * 1024
    arquivos = {f"bloco-{i}.bin": tudo[i : i + mega] for i in range(0, len(tudo), mega)}
    arquivos["nota.txt"] = "\r\n".join(["anotação", *SEM_TOKEN]).encode("utf-16")
    feito = _commitar_com_o_hook(tmp_path, arquivos)
    assert feito.returncode == 0, feito.stdout + feito.stderr


@pytest.mark.parametrize("conteudo", SEM_TOKEN)
def test_hook_aceita_exemplo_e_referencia_do_proton_pass(tmp_path: Path, conteudo: str) -> None:
    feito = _commitar_com_o_hook(tmp_path, conteudo)
    assert feito.returncode == 0, feito.stdout + feito.stderr


def test_pre_push_bloqueia_force_push_na_main_e_alteracao_de_tag_release(tmp_path: Path) -> None:
    git = shutil.which("git")
    if not git:
        pytest.skip("sem git")
    simulador = _simular_uv(tmp_path)
    ambiente = _env_sem_git()
    ambiente["PATH"] = str(simulador) + os.pathsep + ambiente["PATH"]
    ambiente["GIT_CONFIG_GLOBAL"] = os.devnull

    remoto = tmp_path / "origin.git"
    local = tmp_path / "local"
    local.mkdir()

    def rodar(pasta: Path, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            [git, "-c", "user.name=teste", "-c", "user.email=teste@example.com", *args],
            cwd=pasta,
            env=ambiente,
            capture_output=True,
            encoding="utf-8",
        )

    rodar(tmp_path, "init", "-q", "--bare", str(remoto)).check_returncode()
    rodar(local, "init", "-q", "-b", "main").check_returncode()
    rodar(local, "remote", "add", "origin", str(remoto)).check_returncode()
    (local / "a.txt").write_text("v1\n", encoding="utf-8")
    rodar(local, "add", "a.txt").check_returncode()
    rodar(local, "commit", "-q", "-m", "c1").check_returncode()
    rodar(local, "tag", "-a", "v0.1.0", "-m", "v0.1.0").check_returncode()
    rodar(local, "push", "-q", "origin", "main", "v0.1.0").check_returncode()

    # Reescrita da main via commit --amend + push --force deve ser bloqueada pelo pre-push.
    (local / "a.txt").write_text("v2\n", encoding="utf-8")
    rodar(local, "commit", "-q", "--amend", "-am", "c1-amend").check_returncode()
    force_main = rodar(
        local, "-c", f"core.hooksPath={(RAIZ / '.githooks').as_posix()}", "push", "--force", "origin", "main"
    )
    assert force_main.returncode != 0
    assert "reescreve a main" in force_main.stdout + force_main.stderr

    # Sobrescrita de tag publicada v* deve ser bloqueada pelo pre-push.
    rodar(local, "tag", "-f", "-a", "v0.1.0", "-m", "retag").check_returncode()
    force_tag = rodar(
        local, "-c", f"core.hooksPath={(RAIZ / '.githooks').as_posix()}", "push", "--force", "origin", "v0.1.0"
    )
    assert force_tag.returncode != 0
    assert "tag publicada" in force_tag.stdout + force_tag.stderr


def test_gitleaks_tem_a_mesma_regra_do_hook() -> None:
    config = tomllib.loads((RAIZ / ".gitleaks.toml").read_text(encoding="utf-8"))
    assert config["extend"]["useDefault"] is True
    [regra] = [r for r in config["rules"] if r["id"] == "proton-pass-token"]
    assert regra["regex"] in (RAIZ / ".githooks" / "pre-commit").read_text(encoding="utf-8")
    assert all(re.search(regra["regex"], texto) for texto in COM_TOKEN)
    assert not any(re.search(regra["regex"], texto) for texto in SEM_TOKEN)
