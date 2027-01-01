"""Conferência da lista de exclusões do Restic e modelo padrão."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

import utility_belt.restic_excludes as rx
import utility_belt.ui.restic_menu as rm
from utility_belt.tools.restic_backup.main import main as restic_main

needs_restic = pytest.mark.skipif(shutil.which("restic") is None, reason="requer o Restic instalado")


def write(path: Path, text: str = "x") -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def git(repo: Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)


def make_repo(path: Path, tracked: list[str]) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    git(path, "init")
    for name in tracked:
        write(path / name)
        git(path, "add", "-f", "--", name)
    return path


@pytest.fixture
def source(tmp_path: Path) -> Path:
    """Reproduz o caso real: nomes que começam com 'env' e um ambiente virtual."""
    root = tmp_path / "Programas"
    project = make_repo(root / "projeto", ["deploy/enviar-aviso.sh", "src/lib/env.ts", "README.md"])
    write(project / "env" / "Lib" / "site.py")
    write(root / "avulso" / "envelope.txt")
    return root


def rules(tmp_path: Path, *lines: str) -> Path:
    return write(tmp_path / "excludes.txt", "\n".join(lines) + "\n")


# --- Regras aplicadas pelo Restic real ---------------------------------------


@needs_restic
def test_broad_env_rule_reports_versioned_files(source: Path, tmp_path: Path) -> None:
    report = rx.find_excluded_files(source, rules(tmp_path, "**/env*"))
    assert report.excluded == {str(source / "projeto"): ["deploy/enviar-aviso.sh", "src/lib/env.ts"]}
    assert report.unchecked == []


@needs_restic
def test_exact_env_rule_and_template_are_silent(source: Path, tmp_path: Path) -> None:
    assert rx.check_exclude_file(source, rules(tmp_path, "**/env")) == ("", False)
    assert rx.check_exclude_file(source, rx.TEMPLATE_FILE) == ("", False)


@needs_restic
def test_check_matches_full_restic_simulation(tmp_path: Path) -> None:
    """A conferência reduzida deve dar o mesmo resultado de simular a origem inteira."""
    root = tmp_path / "origem"
    names = ["build/a.txt", "docs/build/b.txt", "venv_notes.md", "ação/envelope ç.txt", "pages/[id]/env.ts", "Env.md"]
    outer = make_repo(root / "externo", names)
    # Repositório dentro de pasta que o externo não versiona.
    make_repo(outer / "vendor" / "interno", ["env.py", "ok.py"])
    make_repo(root / "build" / "repo", ["c.txt"])
    write(outer / "vendor" / "solto.txt")
    write(outer / "node_modules" / "[x]" / "env.js")
    excludes = rules(tmp_path, "**/env*", "**/build", "!**/docs/build", "**/venv*", f"{root / 'externo' / 'Env.md'}")

    env = {**os.environ, "RESTIC_PASSWORD": "descartavel"}
    restic = ["restic", "-r", str(tmp_path / "repo"), "--no-cache"]
    subprocess.run([*restic, "init"], env=env, check=True, capture_output=True)
    included, _ = rx._simulate(restic, env, str(root), [str(excludes)])

    expected = {}
    for repo in (outer, outer / "vendor" / "interno", root / "build" / "repo"):
        listed = subprocess.run(["git", "-C", str(repo), "ls-files", "-z"], check=True, capture_output=True)
        tracked = [name for name in os.fsdecode(listed.stdout).split("\0") if name]
        missing = sorted(n for n in tracked if rx._item_key(os.path.normpath(repo / n)) not in included)
        if missing:
            expected[str(repo)] = missing

    assert expected[str(outer)] == sorted(
        ["build/a.txt", "venv_notes.md", "ação/envelope ç.txt", "pages/[id]/env.ts", "Env.md"]
    )
    assert expected[str(root / "build" / "repo")] == ["c.txt"]
    assert rx.find_excluded_files(root, excludes).excluded == expected


@needs_restic
def test_new_file_warns_but_ignored_file_does_not(source: Path, tmp_path: Path) -> None:
    write(source / "projeto" / "src" / "lib" / "env.novo.ts")
    write(source / "projeto" / "src" / "lib" / "env.local")
    write(source / "projeto" / ".gitignore", "*.local\n")
    report = rx.find_excluded_files(source, rules(tmp_path, "**/env.*"))
    assert report.excluded[str(source / "projeto")] == ["src/lib/env.novo.ts", "src/lib/env.ts"]


@needs_restic
def test_deleted_file_and_fake_git_marker_are_ignored(source: Path, tmp_path: Path) -> None:
    (source / "projeto" / "src" / "lib" / "env.ts").unlink()
    write(source / "projeto" / ".uv-cache" / ".git", "")
    report = rx.find_excluded_files(source, rules(tmp_path, "**/env*"))
    assert report.excluded == {str(source / "projeto"): ["deploy/enviar-aviso.sh"]}
    assert report.unchecked == []


@needs_restic
def test_source_inside_repository(source: Path, tmp_path: Path) -> None:
    report = rx.find_excluded_files(source / "projeto" / "src", rules(tmp_path, "**/env*"))
    assert report.excluded == {str(source / "projeto" / "src"): ["lib/env.ts"]}


@needs_restic
def test_invalid_rule_is_reported_as_unchecked(source: Path, tmp_path: Path) -> None:
    warning, confirm = rx.check_exclude_file(source, rules(tmp_path, "**/[env"))
    assert "Não foi possível conferir" in warning
    assert confirm is False


# --- Avisos que não dependem do Restic ----------------------------------------


def test_missing_list_warns_and_no_list_is_silent(tmp_path: Path) -> None:
    warning, confirm = rx.check_exclude_file(tmp_path, tmp_path / "sumiu.txt")
    assert "não existe" in warning and confirm is False
    assert rx.check_exclude_file(tmp_path, "") == ("", False)


def test_restic_absent_is_reported(source: Path, tmp_path: Path) -> None:
    with patch.object(rx, "_run", side_effect=FileNotFoundError("restic")):
        warning, confirm = rx.check_exclude_file(source, rules(tmp_path, "**/env*"))
    assert "Não foi possível conferir" in warning and confirm is False


def test_long_report_is_truncated() -> None:
    text = rx.format_report(rx.ExclusionReport({"repo": [f"env{i}" for i in range(25)]}))
    assert "25 arquivo(s)" in text and "... e mais 5" in text


# --- Menu e CLI -----------------------------------------------------------------


@pytest.mark.parametrize(("answer", "runs"), [(False, False), (None, False), (True, True)])
def test_menu_asks_before_backup(tmp_path: Path, answer: bool | None, runs: bool) -> None:
    excludes = str(rules(tmp_path, "**/env*"))
    profile = {"restic": {"repo": "repo", "source": "origem", "exclude_file": excludes}}
    with patch.object(rm, "get_profile", return_value=profile), \
         patch.object(rm, "check_exclude_file", return_value=("aviso", True)), \
         patch.object(rm, "prompt", side_effect=[False, answer]) as prompt, \
         patch.object(rm, "run_restic", return_value=MagicMock(returncode=0)) as run:
        rm.do_backup()
    assert prompt.call_args.kwargs["default"] is False
    assert run.called is runs
    if runs:
        assert run.call_args.args[0] == ["-r", "repo", "backup", "origem", "--exclude-file", excludes]


def test_menu_dry_run_only_warns(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    profile = {"restic": {"repo": "repo", "source": "origem", "exclude_file": str(rules(tmp_path, "**/env*"))}}
    with patch.object(rm, "get_profile", return_value=profile), \
         patch.object(rm, "check_exclude_file", return_value=("deploy/enviar-aviso.sh", True)), \
         patch.object(rm, "prompt", return_value=True) as prompt, \
         patch.object(rm, "run_restic", return_value=None) as run:
        rm.do_backup()
    assert prompt.call_count == 1 and run.called
    assert "deploy/enviar-aviso.sh" in capsys.readouterr().out


@pytest.mark.parametrize(
    ("flags", "tty", "answer", "code", "asked"),
    [
        ([], True, "", 1, True),
        ([], True, "s", 0, True),
        ([], False, "", 0, False),
        (["--non-interactive"], True, "", 0, False),
        (["--dry-run"], True, "", 0, False),
    ],
)
def test_cli_confirmation(
    tmp_path: Path, monkeypatch, capsys, flags: list[str], tty: bool, answer: str, code: int, asked: bool
) -> None:
    module = "utility_belt.tools.restic_backup.main"
    (tmp_path / "origem").mkdir()
    write(tmp_path / "repo" / "config")
    argv = ["restic_backup", "backup", "--source", str(tmp_path / "origem"), "--repo", str(tmp_path / "repo"),
            "--exclude-file", str(rules(tmp_path, "**/env*")), *flags]
    monkeypatch.setenv("RESTIC_PASSWORD", "segredo")
    monkeypatch.setattr(sys, "argv", argv)
    monkeypatch.setattr(sys, "stdin", MagicMock(isatty=lambda: tty))
    with patch(f"{module}.shutil.which", return_value="restic"), \
         patch(f"{module}.get_profile", return_value={}), \
         patch(f"{module}.record_audit"), \
         patch(f"{module}.check_exclude_file", return_value=("src/lib/env.ts", True)), \
         patch(f"{module}.subprocess.run", return_value=MagicMock(returncode=0, stderr="")) as run, \
         patch("builtins.input", return_value=answer) as ask:
        assert restic_main() == code
    assert ask.called is asked
    assert run.called is (code == 0)
    assert "src/lib/env.ts" in capsys.readouterr().err


# --- Modelo -----------------------------------------------------------------------


def test_template_uses_exact_names() -> None:
    template = rx._rules(rx.TEMPLATE_FILE)
    assert "**/env" in template and "**/venv" in template
    assert "**/env*" not in template and "**/venv*" not in template


def run_excludes(monkeypatch, config: dict, *args: str) -> MagicMock:
    module = "utility_belt.tools.restic_backup.main"
    monkeypatch.setattr(sys, "argv", ["restic_backup", "excludes", *args])
    with patch(f"{module}.load_config", return_value={}), \
         patch(f"{module}.get_profile", return_value=config), \
         patch(f"{module}.set_profile") as save:
        assert restic_main() == 0
    return save


def test_excludes_command_creates_and_links_profile(tmp_path: Path, monkeypatch) -> None:
    target = tmp_path / "config" / "restic_excludes.txt"
    monkeypatch.setattr("utility_belt.tools.restic_backup.main.default_exclude_file", lambda: target)
    save = run_excludes(monkeypatch, {"restic": {"repo": "r"}})
    assert rx._rules(target) == rx._rules(rx.TEMPLATE_FILE)
    save.assert_called_once_with("padrao", {"restic": {"repo": "r", "exclude_file": str(target)}})


def test_excludes_command_never_overwrites(tmp_path: Path, monkeypatch, capsys) -> None:
    own = rules(tmp_path, "**/env*", "**/meu-cache")
    before = own.read_bytes()
    save = run_excludes(monkeypatch, {"restic": {"exclude_file": str(own)}})
    output = capsys.readouterr().out
    assert own.read_bytes() == before and not save.called
    assert "não foi alterada" in output and "**/meu-cache" in output


def test_menu_offers_template_only_when_missing(tmp_path: Path) -> None:
    own = rules(tmp_path, "**/meu-cache")
    missing = tmp_path / "nova" / "lista.txt"
    with patch.object(rm, "prompt", return_value=True) as prompt:
        assert rm._offer_exclude_template(str(own)) == str(own)
        assert not prompt.called
        assert rm._offer_exclude_template(str(missing)) == str(missing)
    assert rx._rules(own) == ["**/meu-cache"]
    assert missing.is_file()
    with patch.object(rm, "prompt", return_value=False):
        assert rm._offer_exclude_template("") == ""
