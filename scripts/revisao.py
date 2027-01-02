"""Mostra as revisões cruzadas abertas e quem deve agir agora.

Uso: uv run python -X utf8 scripts/revisao.py

Busca o remoto (git fetch --prune) e procura arquivos docs/revisoes/*.md em todas as branches
locais e remotas de origin (ou na cópia do remoto, quando a local está atrás), escolhe a cópia
que vale de cada revisão e diz a branch, onde ela está aberta (worktree), a rodada, quem age
agora e o próximo passo. Protocolo completo em docs/review.md.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

PASTA = "docs/revisoes"
MAX_RODADAS = 3
CAMPOS = ("assunto", "branch", "base", "nivel", "autor", "revisor", "estado", "rodada")

# estado -> quem age agora (None = revisão encerrada)
ESTADOS: dict[str, str | None] = {
    "aguardando-revisor": "REVISOR",
    "aguardando-autor": "AUTOR",
    "aguardando-responsavel": "RESPONSÁVEL",
    "impasse": "RESPONSÁVEL",
    "ajuste-solicitado": "AUTOR",
    "conferencia-solicitada": "REVISOR",
    "aprovado": None,
}


def proximo_passo(campos: dict[str, str]) -> str | None:
    """Instrução para quem age agora, conforme o estado e a rodada."""
    estado = campos.get("estado")
    branch = campos.get("branch", "?")
    base = campos.get("base", "main")
    rodada = campos.get("rodada", "1")
    if estado == "aguardando-revisor":
        if rodada == "1":
            return (
                f"Revisor: trabalhe na branch {branch}, leia o arquivo inteiro, revise "
                f"`git diff {base}...{branch}` e escreva a rodada 1 (docs/review.md)."
            )
        anterior = int(rodada) - 1 if rodada.isdigit() else "?"
        return (
            f"Revisor: a rodada {rodada} é de conferência. Na branch {branch}, leia as respostas "
            f"do autor à rodada {anterior}, confira só os commits feitos depois dela "
            f"(`git log {base}..{branch}`) e responda às recusas. Não reabra pontos encerrados."
        )
    if estado == "conferencia-solicitada":
        return (
            f"Revisor: o responsável pediu uma conferência extra. Na branch {branch}, leia o "
            "último item de 'Decisões do responsável', confira só os commits que ele indica e "
            "escreva os achados na última seção 'Conferência extra' (docs/review.md). Passe a "
            "vez com commit e push."
        )
    if estado == "aguardando-autor":
        return (
            f"Autor: responda a cada achado da rodada {rodada} (ou da última conferência extra), "
            "aplique o que aceitar e passe a vez com commit e push (docs/review.md)."
        )
    if estado == "ajuste-solicitado":
        return (
            "Autor: aplique o que está em 'Decisões do responsável', atualize o Resultado e "
            "devolva para aguardando-responsavel (docs/review.md)."
        )
    if estado == "aguardando-responsavel":
        return "Responsável: leia a seção Resultado e aprove ou peça ajustes ao autor."
    if estado == "impasse":
        return (
            "Responsável: decida os pontos em desacordo listados no Resultado. O autor registra "
            "a decisão em 'Decisões do responsável'."
        )
    return None


def ler_cabecalho(texto: str) -> dict[str, str]:
    """Lê o cabeçalho `chave: valor` entre as linhas `---` do início do arquivo."""
    linhas = texto.splitlines()
    if not linhas or linhas[0].strip() != "---":
        raise ValueError("arquivo sem cabeçalho (primeira linha deve ser ---)")
    campos: dict[str, str] = {}
    for linha in linhas[1:]:
        if linha.strip() == "---":
            return campos
        chave, sep, valor = linha.partition(":")
        if sep:
            campos[chave.strip()] = valor.strip()
    raise ValueError("cabeçalho sem a linha --- de fechamento")


def validar(campos: dict[str, str]) -> list[str]:
    """Devolve a lista de erros do cabeçalho (vazia quando está válido)."""
    erros = [f"campo ausente: {c}" for c in CAMPOS if not campos.get(c)]
    estado = campos.get("estado")
    if estado and estado not in ESTADOS:
        erros.append(f"estado inválido: {estado} (use {', '.join(ESTADOS)})")
    rodada = campos.get("rodada", "")
    if rodada and (not rodada.isdigit() or not 1 <= int(rodada) <= MAX_RODADAS):
        erros.append(f"rodada inválida: {rodada} (de 1 a {MAX_RODADAS})")
    if campos.get("nivel") and campos["nivel"] not in {"0", "1", "2"}:
        erros.append(f"nível inválido: {campos['nivel']} (use 0, 1 ou 2)")
    if campos.get("base") and campos.get("base") == campos.get("branch"):
        erros.append("base igual à branch: o diff fica vazio (docs/review.md, 'Quando abrir')")
    return erros


def _env_git(cwd: Path | None) -> dict[str, str] | None:
    if cwd is None:
        return None
    return {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}


def _git(*args: str, cwd: Path | None = None) -> str:
    resultado = subprocess.run(
        ["git", *args],
        cwd=cwd,
        env=_env_git(cwd),
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    return resultado.stdout


def _worktrees(cwd: Path | None) -> dict[str, str]:
    """Mapeia branch -> pasta onde ela está aberta."""
    mapa: dict[str, str] = {}
    pasta = ""
    for linha in _git("worktree", "list", "--porcelain", cwd=cwd).splitlines():
        if linha.startswith("worktree "):
            pasta = linha.removeprefix("worktree ")
        elif linha.startswith("branch refs/heads/"):
            mapa[linha.removeprefix("branch refs/heads/")] = pasta
    return mapa


def _ok(*args: str, cwd: Path | None = None) -> bool:
    return subprocess.run(["git", *args], cwd=cwd, env=_env_git(cwd), capture_output=True).returncode == 0


def buscar_remoto(cwd: Path | None = None) -> str | None:
    """Traz do remoto o que o outro lado enviou (`git fetch --prune`). Devolve o erro, se houver."""
    resultado = subprocess.run(
        ["git", "fetch", "--quiet", "--prune", "origin"],
        cwd=cwd,
        env=_env_git(cwd),
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    return None if resultado.returncode == 0 else (resultado.stderr.strip() or "falha no fetch")


def _ref_para_ler(branch: str, cwd: Path | None) -> tuple[str, str | None]:
    """De onde ler a branch: a local ou, se ela está atrás de origin/<branch>, a do remoto.

    Autor e revisor podem trabalhar em cópias diferentes; a vez passada por push só aparece
    aqui depois do fetch, e a cópia local ainda estaria na vez anterior.
    """
    remota = f"refs/remotes/origin/{branch}"
    if not _ok("show-ref", "--verify", "--quiet", remota, cwd=cwd):
        return branch, None
    if _ok("merge-base", "--is-ancestor", remota, branch, cwd=cwd):
        return branch, None  # em dia ou à frente do remoto
    if _ok("merge-base", "--is-ancestor", branch, remota, cwd=cwd):
        return (
            remota,
            f"a branch local está atrás de origin/{branch}: rode `git pull` nela antes de agir.",
        )
    return branch, (
        f"a branch local e origin/{branch} divergiram: o autor deve juntá-las antes de seguir."
    )


def _arquivos(branch: str, cwd: Path | None) -> list[str]:
    # -z evita que o git coloque entre aspas caminhos com acento ou espaço.
    saida = _git("ls-tree", "-r", "-z", "--name-only", branch, "--", PASTA, cwd=cwd)
    return [p for p in saida.split("\0") if p]


def _copia_que_vale(copias: list[dict[str, str]]) -> dict[str, str] | None:
    """Escolhe, entre as cópias de uma revisão em várias branches, a que vale."""
    # 1. A cópia que está na própria branch que ela declara.
    for copia in copias:
        if copia.get("branch") and copia["encontrado_em"] == copia["branch"]:
            return copia
    # 2. A branch declarada não existe mais: um encerramento registrado em qualquer cópia vale.
    if any(c.get("estado") == "aprovado" for c in copias):
        return None
    # 3. Só restam cópias abertas fora da branch declarada: mostra a primeira, com aviso.
    copia = dict(copias[0])
    copia["aviso"] = (
        f"a branch declarada ({copia.get('branch', '?')}) não existe; cópia encontrada em "
        f"{copia['encontrado_em']}. O autor deve corrigir o cabeçalho ou encerrar a revisão."
    )
    return copia


def _branches_remotas_exclusivas(locais: set[str], cwd: Path | None) -> list[tuple[str, str]]:
    """Branches presentes só em `refs/remotes/origin`, ignorando referências simbólicas como HEAD."""
    saida = _git(
        "for-each-ref",
        "--format=%(refname)\t%(symref)",
        "refs/remotes/origin",
        cwd=cwd,
    )
    exclusivas: list[tuple[str, str]] = []
    prefixo = "refs/remotes/origin/"
    for linha in saida.splitlines():
        ref, _, symref = linha.partition("\t")
        if not ref.startswith(prefixo) or symref:
            continue
        nome = ref.removeprefix(prefixo)
        if not nome or nome == "HEAD" or nome in locais:
            continue
        exclusivas.append((nome, ref))
    return sorted(exclusivas)


def revisoes_abertas(cwd: Path | None = None) -> list[dict[str, str]]:
    """Lista as revisões não encerradas, uma por arquivo, olhando branches locais e de `origin`."""
    locais = sorted(_git("for-each-ref", "--format=%(refname:short)", "refs/heads", cwd=cwd).split())
    alvos: list[tuple[str, str, str | None]] = []
    for branch in locais:
        ref, aviso_remoto = _ref_para_ler(branch, cwd)
        alvos.append((branch, ref, aviso_remoto))
    for branch, ref in _branches_remotas_exclusivas(set(locais), cwd):
        alvos.append((branch, ref, f"só existe em origin/{branch}: rode `git switch {branch}` antes de agir."))

    copias: dict[str, list[dict[str, str]]] = {}
    for branch, ref, aviso_remoto in alvos:
        for arquivo in _arquivos(ref, cwd):
            if not arquivo.endswith(".md") or Path(arquivo).name.startswith("_"):
                continue
            try:
                campos = ler_cabecalho(_git("show", f"{ref}:{arquivo}", cwd=cwd))
            except ValueError as erro:
                campos = {"erro": str(erro)}
            campos["arquivo"] = arquivo
            campos["encontrado_em"] = branch
            if aviso_remoto:
                campos["aviso_remoto"] = aviso_remoto
            copias.setdefault(arquivo, []).append(campos)
    abertas = []
    for lista in copias.values():
        copia = _copia_que_vale(lista)
        if copia is not None and copia.get("estado") != "aprovado":
            abertas.append(copia)
    return abertas


def descrever(revisao: dict[str, str], worktrees: dict[str, str]) -> str:
    branch = revisao.get("branch") or revisao["encontrado_em"]
    estado = revisao.get("estado", "?")
    linhas = [revisao["arquivo"]]
    if "erro" in revisao:
        linhas.append(f"  ERRO no cabeçalho: {revisao['erro']} (o autor deve corrigir)")
    else:
        linhas += [f"  ERRO: {erro}" for erro in validar(revisao)]
    if "aviso" in revisao:
        linhas.append(f"  AVISO: {revisao['aviso']}")
    if "aviso_remoto" in revisao:
        linhas.append(f"  AVISO: {revisao['aviso_remoto']}")
    pasta = worktrees.get(branch)
    onde = f"aberta em {pasta}" if pasta else "não está aberta em nenhuma pasta"
    linhas += [
        f"  branch: {branch} ({onde})",
        f"  base: {revisao.get('base', '?')} | nível {revisao.get('nivel', '?')} | "
        f"rodada {revisao.get('rodada', '?')}/{MAX_RODADAS}",
        f"  autor: {revisao.get('autor', '?')} | revisor: {revisao.get('revisor', '?')}",
        f"  estado: {estado} -> age agora: {ESTADOS.get(estado) or '?'}",
    ]
    passo = proximo_passo(revisao)
    if passo:
        linhas.append(f"  próximo passo: {passo}")
    return "\n".join(linhas)


def main() -> int:
    erro_remoto = buscar_remoto()
    if erro_remoto:
        print(
            f"Não consegui buscar o remoto ({erro_remoto}); mostrando só as branches locais.",
            file=sys.stderr,
        )
    try:
        abertas = revisoes_abertas()
        worktrees = _worktrees(None)
    except subprocess.CalledProcessError as erro:
        print(f"Falha ao consultar o git: {erro.stderr.strip()}", file=sys.stderr)
        return 1
    if not abertas:
        print("Nenhuma revisão aberta.")
        return 0
    print(f"Revisões abertas: {len(abertas)}\n")
    print("\n\n".join(descrever(r, worktrees) for r in abertas))
    return 0


if __name__ == "__main__":
    sys.exit(main())
