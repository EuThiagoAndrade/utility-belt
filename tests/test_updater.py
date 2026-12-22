"""Testes dedicados para autoatualização (updater, CLI belt update e menu Sistema)."""

from __future__ import annotations

import re
from unittest.mock import MagicMock, patch

from typer.testing import CliRunner

from utility_belt import menu
from utility_belt.cli import app
from utility_belt.updater import UpgradeResult, run_upgrade

runner = CliRunner()
ANSI_RE = re.compile(r"\x1b\[[0-9;]*[mK]")


def _strip_ansi(text: str) -> str:
    return ANSI_RE.sub("", text)


def test_run_upgrade_uv_missing() -> None:
    with patch("utility_belt.updater.shutil.which", return_value=None), \
         patch("utility_belt.updater.subprocess.run") as mock_run:
        res = run_upgrade(interactive=False)
        mock_run.assert_not_called()
        assert res.returncode == 2
        assert res.status == "uv_missing"
        assert "uv" in res.summary.lower()


def test_run_upgrade_success_updated_interactive_advises_restart(capsys) -> None:
    proc = MagicMock(returncode=0, stderr="Updated utility-belt v0.5.0 -> v0.6.0\n")
    with patch("utility_belt.updater.shutil.which", return_value="/usr/bin/uv"), \
         patch("utility_belt.updater.subprocess.run", return_value=proc) as mock_run:
        res = run_upgrade(interactive=True)
        mock_run.assert_called_once()
        cmd = mock_run.call_args.args[0]
        assert cmd == ["/usr/bin/uv", "tool", "upgrade", "utility-belt"]
        assert res.returncode == 0
        assert res.status == "updated"
        assert "reabrir" in res.details.lower() or "abra o utility belt novamente" in res.details.lower()
        captured = capsys.readouterr()
        assert "uv tool upgrade utility-belt" in captured.out
        assert "Updated utility-belt" in captured.err


def test_run_upgrade_success_up_to_date_does_not_advise_restart() -> None:
    proc = MagicMock(returncode=0, stderr="Nothing to upgrade\n")
    with patch("utility_belt.updater.shutil.which", return_value="/usr/bin/uv"), \
         patch("utility_belt.updater.subprocess.run", return_value=proc):
        res = run_upgrade(interactive=True)
        assert res.returncode == 0
        assert res.status == "up_to_date"
        assert "mais recente" in res.summary.lower()
        assert res.details == ""


def test_run_upgrade_handles_non_str_stderr_mock_safely() -> None:
    proc = MagicMock(returncode=0)
    proc.stderr = MagicMock()  # Não é str; guarda R1 deve evitar TypeError em sys.stderr.write
    with patch("utility_belt.updater.shutil.which", return_value="uv"), \
         patch("utility_belt.updater.subprocess.run", return_value=proc):
        res = run_upgrade(interactive=False)
        assert res.returncode == 0
        assert res.status == "updated"


def test_run_upgrade_windows_lock_error() -> None:
    proc = MagicMock(
        returncode=1,
        stderr="error: failed to remove belt.exe: Access is denied. (os error 5)\n",
    )
    with patch("utility_belt.updater.shutil.which", return_value="uv.exe"), \
         patch("utility_belt.updater.os.name", "nt"), \
         patch("utility_belt.updater.subprocess.run", return_value=proc):
        res = run_upgrade(interactive=True)
        assert res.returncode == 1
        assert res.status == "windows_lock"
        assert "windows" in res.summary.lower()
        assert "uv tool upgrade utility-belt" in res.details


def test_run_upgrade_not_installed_as_uv_tool() -> None:
    proc = MagicMock(returncode=2, stderr="error: Tool `utility-belt` is not installed\n")
    with patch("utility_belt.updater.shutil.which", return_value="uv"), \
         patch("utility_belt.updater.subprocess.run", return_value=proc):
        res = run_upgrade(interactive=False)
        assert res.returncode == 2
        assert res.status == "not_installed"
        assert "uv tool install" in res.details


def test_run_upgrade_generic_failure() -> None:
    proc = MagicMock(returncode=1, stderr="error: network timeout\n")
    with patch("utility_belt.updater.shutil.which", return_value="uv"), \
         patch("utility_belt.updater.subprocess.run", return_value=proc):
        res = run_upgrade(interactive=False)
        assert res.returncode == 1
        assert res.status == "failed"


def test_run_upgrade_keyboard_interrupt() -> None:
    with patch("utility_belt.updater.shutil.which", return_value="uv"), \
         patch("utility_belt.updater.subprocess.run", side_effect=KeyboardInterrupt):
        res = run_upgrade(interactive=True)
        assert res.returncode == 130
        assert res.status == "cancelled"


def test_run_upgrade_file_not_found_and_os_error() -> None:
    with patch("utility_belt.updater.shutil.which", return_value="uv"), \
         patch("utility_belt.updater.subprocess.run", side_effect=FileNotFoundError("no uv")):
        res = run_upgrade(interactive=False)
        assert res.returncode == 2
        assert res.status == "uv_missing"

    with patch("utility_belt.updater.shutil.which", return_value="uv"), \
         patch("utility_belt.updater.subprocess.run", side_effect=OSError("permission error")):
        res = run_upgrade(interactive=False)
        assert res.returncode == 1
        assert res.status == "failed"


def test_cli_update_help() -> None:
    result = runner.invoke(app, ["update", "--help"])
    assert result.exit_code == 0
    clean = _strip_ansi(result.output).lower()
    assert "uv tool upgrade" in clean


def test_cli_update_propagates_success_and_error() -> None:
    ok_res = UpgradeResult(0, "up_to_date", "O Utility Belt já está na versão mais recente.")
    with patch("utility_belt.cli.run_upgrade", return_value=ok_res) as mock_up:
        result = runner.invoke(app, ["update"])
        mock_up.assert_called_once_with(interactive=False)
        assert result.exit_code == 0
        assert "versão mais recente" in _strip_ansi(result.output)

    err_res = UpgradeResult(2, "uv_missing", "Executável 'uv' não encontrado no PATH.", "Instale o uv.")
    with patch("utility_belt.cli.run_upgrade", return_value=err_res):
        result = runner.invoke(app, ["update"])
        assert result.exit_code == 2


def test_menu_run_update_cancels_without_running() -> None:
    with patch("utility_belt.menu.prompt", return_value=False) as mock_prompt, \
         patch("utility_belt.menu.run_upgrade") as mock_up, \
         patch("utility_belt.menu.message") as mock_msg:
        menu._run_update()
        mock_up.assert_not_called()
        assert mock_prompt.call_args.kwargs.get("default") is False
        assert any(call.args[0] == "CANCELADO" for call in mock_msg.call_args_list)


def test_menu_run_update_executes_when_confirmed() -> None:
    ok_res = UpgradeResult(
        0,
        "updated",
        "Utility Belt atualizado com sucesso!",
        "Feche e abra o Utility Belt novamente para carregar a nova versão.",
    )
    with patch("utility_belt.menu.prompt", return_value=True), \
         patch("utility_belt.menu.run_upgrade", return_value=ok_res) as mock_up, \
         patch("utility_belt.menu.message") as mock_msg:
        menu._run_update()
        mock_up.assert_called_once_with(interactive=True)
        assert any(call.args[0] == "SUCESSO" for call in mock_msg.call_args_list)
