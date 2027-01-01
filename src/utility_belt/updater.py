"""Atualização integrada do Utility Belt via uv tool upgrade."""

from __future__ import annotations

import glob
import os
import shutil
import subprocess
import sys
from dataclasses import dataclass

import typer

UPGRADE_ARGS = ("tool", "upgrade", "utility-belt")
UPGRADE_COMMAND_STR = "uv tool upgrade utility-belt"
# Diferente de 'upgrade', recria os atalhos mesmo se a versão já for a atual.
REINSTALL_COMMAND_STR = (
    'uv tool install --force "git+https://github.com/EuThiagoAndrade/utility-belt.git@main"'
)
_LAUNCHERS = ("belt.exe", "utility-belt.exe")

_WINDOWS_LOCK_HINTS = (
    "os error 5",
    "os error 32",
    "access is denied",
    "acesso negado",
    "being used by another process",
    "usado por outro processo",
    "sharing violation",
    "failed to remove",
)


@dataclass(frozen=True)
class UpgradeResult:
    """Resultado estruturado da tentativa de atualização do Utility Belt."""

    returncode: int
    status: str
    summary: str
    details: str = ""
    stderr: str = ""


def _is_windows_lock_error(stderr: str) -> bool:
    if os.name != "nt" or not stderr:
        return False
    lowered = stderr.lower()
    return any(hint in lowered for hint in _WINDOWS_LOCK_HINTS)


def _is_not_installed_error(stderr: str) -> bool:
    if not stderr:
        return False
    lowered = stderr.lower()
    return "is not installed" in lowered or "não está instalado" in lowered


def _is_up_to_date(stderr: str) -> bool:
    return "nothing to upgrade" in stderr.lower()


def _launcher_dir(uv_exe: str) -> str | None:
    """Pasta onde o uv instala os atalhos das ferramentas."""
    try:
        res = subprocess.run(
            [uv_exe, "tool", "dir", "--bin"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
    except OSError:
        return None
    return res.stdout.strip() or None if res.returncode == 0 else None


def _discard(path: str) -> None:
    try:
        os.remove(path)
    except OSError:
        pass  # Ainda em uso; sai na próxima atualização.


def _set_launchers_aside(uv_exe: str) -> list[tuple[str, str]]:
    """Renomeia os atalhos: o Windows não deixa substituir um executável em uso, mas deixa renomear."""
    folder = _launcher_dir(uv_exe) if os.name == "nt" else None
    if not folder:
        return []
    moved = []
    for name in _LAUNCHERS:
        launcher = os.path.join(folder, name)
        for leftover in glob.glob(glob.escape(launcher) + ".old*"):
            _discard(leftover)
        backup = f"{launcher}.old-{os.getpid()}"
        try:
            os.replace(launcher, backup)
        except OSError:
            continue  # Ausente ou bloqueado: o uv segue e relata o erro, se houver.
        moved.append((launcher, backup))
    return moved


def _restore_launchers(moved: list[tuple[str, str]]) -> None:
    """Devolve os atalhos que o uv não recriou e descarta as cópias dos demais."""
    for launcher, backup in moved:
        if os.path.exists(launcher):
            _discard(backup)
            continue
        try:
            os.replace(backup, launcher)
        except OSError as exc:
            typer.echo(f"Não foi possível restaurar '{launcher}' (cópia em '{backup}'): {exc}", err=True)


def run_upgrade(*, interactive: bool = False) -> UpgradeResult:
    """Executa 'uv tool upgrade utility-belt' com diagnóstico orientado e retorno real."""
    uv_exe = shutil.which("uv")
    if not uv_exe:
        return UpgradeResult(
            returncode=2,
            status="uv_missing",
            summary="Executável 'uv' não encontrado no PATH.",
            details=(
                "Instale o uv (https://docs.astral.sh/uv/) e tente novamente, "
                f"ou execute manualmente: {UPGRADE_COMMAND_STR}"
            ),
        )

    typer.echo(f"Executando '{UPGRADE_COMMAND_STR}'...")

    moved: list[tuple[str, str]] = []
    try:
        moved = _set_launchers_aside(uv_exe)
        res = subprocess.run(
            [uv_exe, *UPGRADE_ARGS],
            stdout=None,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
    except KeyboardInterrupt:
        return UpgradeResult(
            returncode=130,
            status="cancelled",
            summary="Atualização cancelada pelo usuário.",
        )
    except FileNotFoundError as exc:
        return UpgradeResult(
            returncode=2,
            status="uv_missing",
            summary="Executável 'uv' não pôde ser encontrado ao iniciar a atualização.",
            details=str(exc),
        )
    except OSError as exc:
        return UpgradeResult(
            returncode=1,
            status="failed",
            summary="Não foi possível iniciar o comando de atualização.",
            details=str(exc),
        )
    finally:
        _restore_launchers(moved)

    stderr_text = res.stderr if isinstance(res.stderr, str) else ""
    if stderr_text:
        sys.stderr.write(stderr_text)
        sys.stderr.flush()

    if res.returncode == 0:
        if _is_up_to_date(stderr_text):
            return UpgradeResult(
                returncode=0,
                status="up_to_date",
                summary="O Utility Belt já está na versão mais recente.",
                stderr=stderr_text,
            )
        details = (
            "Feche e abra o Utility Belt novamente para carregar a nova versão."
            if interactive
            else ""
        )
        return UpgradeResult(
            returncode=0,
            status="updated",
            summary="Utility Belt atualizado com sucesso!",
            details=details,
            stderr=stderr_text,
        )

    if _is_windows_lock_error(stderr_text):
        return UpgradeResult(
            returncode=res.returncode,
            status="windows_lock",
            summary=(
                "O Windows impediu a substituição do executável enquanto o Utility Belt está em uso."
            ),
            details=(
                "Feche todas as janelas do Utility Belt e execute no terminal:\n"
                f"  {REINSTALL_COMMAND_STR}"
            ),
            stderr=stderr_text,
        )

    if _is_not_installed_error(stderr_text):
        return UpgradeResult(
            returncode=res.returncode,
            status="not_installed",
            summary="O Utility Belt não está instalado como ferramenta global do uv.",
            details=(
                f"O comando '{UPGRADE_COMMAND_STR}' aplica-se a instalações feitas com:\n"
                f"  {REINSTALL_COMMAND_STR}"
            ),
            stderr=stderr_text,
        )

    return UpgradeResult(
        returncode=res.returncode,
        status="failed",
        summary=f"Falha ao atualizar o Utility Belt (código {res.returncode}).",
        details="Verifique a saída acima e sua conexão com a internet antes de tentar novamente.",
        stderr=stderr_text,
    )
