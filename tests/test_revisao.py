"""Testes do fluxo de revisão cruzada (docs/review.md e scripts/revisao.py)."""

from __future__ import annotations

import importlib.util
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("revisao", RAIZ / "scripts" / "revisao.py")
revisao = importlib.util.module_from_spec(_spec)
assert _spec and _spec.loader
_spec.loader.exec_module(revisao)

CABECALHO = """---
assunto: governanca-moderna
branch: {branch}
base: main
nivel: 2
autor: Antigravity (Gemini)
revisor: -
estado: {estado}
rodada: {rodada}
---

# Revisão: governanca-moderna
"""


def cabecalho(estado: str = "aguardando-revisor", branch: str = "chore/governanca-moderna", rodada: str = "1") -> str:
    return CABECALHO.format(estado=estado, branch=branch, rodada=rodada)


# --- cabeçalho e validação -------------------------------------------------------------------


def test_le_cabecalho_valido() -> None:
    campos = revisao.ler_cabecalho(cabecalho())
    assert campos["branch"] == "chore/governanca-moderna"
    assert campos["estado"] == "aguardando-revisor"
    assert revisao.validar(campos) == []


def test_cabecalho_ausente_ou_aberto_falha() -> None:
    with pytest.raises(ValueError):
        revisao.ler_cabecalho("# sem cabeçalho")
    with pytest.raises(ValueError):
        revisao.ler_cabecalho("---\nassunto: x\n")


def test_validar_aponta_estado_rodada_e_campos() -> None:
    campos = revisao.ler_cabecalho(cabecalho(estado="pronto", rodada="4"))
    del campos["autor"]
    erros = revisao.validar(campos)
    assert any("estado inválido" in e for e in erros)
    assert any("rodada inválida" in e for e in erros)
    assert any("campo ausente: autor" in e for e in erros)


def test_nivel_zero_e_valido_mas_base_igual_a_branch_nao() -> None:
    campos = revisao.ler_cabecalho(cabecalho(branch="revisao/textos"))
    campos["nivel"] = "0"
    assert revisao.validar(campos) == []
    campos["base"] = "revisao/textos"
    assert any("base igual à branch" in e for e in revisao.validar(campos))


def test_todo_estado_aberto_tem_quem_age_e_proximo_passo() -> None:
    for estado, quem in revisao.ESTADOS.items():
        if quem:
            assert revisao.proximo_passo({"estado": estado, "rodada": "1"}), estado


def test_ajuste_do_responsavel_devolve_a_vez_ao_autor() -> None:
    assert revisao.ESTADOS["ajuste-solicitado"] == "AUTOR"
    passo = revisao.proximo_passo({"estado": "ajuste-solicitado"})
    assert "Decisões do responsável" in passo
    assert "aguardando-responsavel" in passo


def test_rodada_seguinte_e_so_de_conferencia() -> None:
    primeira = revisao.proximo_passo(revisao.ler_cabecalho(cabecalho(rodada="1")))
    segunda = revisao.proximo_passo(revisao.ler_cabecalho(cabecalho(rodada="2")))
    assert "git diff main...chore/governanca-moderna" in primeira
    assert "conferência" in segunda
    assert "rodada 1" in segunda
    assert "Não reabra" in segunda


def test_revisoes_versionadas_tem_cabecalho_valido() -> None:
    for arquivo in (RAIZ / "docs" / "revisoes").glob("*.md"):
        if arquivo.name.startswith("_"):
            continue
        campos = revisao.ler_cabecalho(arquivo.read_text(encoding="utf-8"))
        assert revisao.validar(campos) == [], arquivo.name


# --- descoberta em repositório git real ------------------------------------------------------


def _env_sem_git() -> dict[str, str]:
    return {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}


@pytest.fixture
def repo(tmp_path: Path):
    if not shutil.which("git"):
        pytest.skip("git indisponível")

    env = _env_sem_git()

    def git(*args: str) -> None:
        subprocess.run(["git", *args], cwd=tmp_path, env=env, check=True, capture_output=True)

    git("init", "-q", "-b", "main")
    git("config", "user.email", "teste@example.invalid")
    git("config", "user.name", "Teste")
    (tmp_path / ".sem-hooks").mkdir()
    git("config", "core.hooksPath", str(tmp_path / ".sem-hooks"))
    (tmp_path / "README.md").write_text("x", encoding="utf-8")
    git("add", "README.md")
    git("commit", "-q", "-m", "inicio")

    def gravar(nome: str, texto: str, mensagem: str) -> None:
        destino = tmp_path / "docs" / "revisoes"
        destino.mkdir(parents=True, exist_ok=True)
        (destino / nome).write_text(texto, encoding="utf-8")
        git("add", "docs")
        git("commit", "-q", "-m", mensagem)

    return tmp_path, git, gravar


def _git_limpo(*args: str) -> str:
    resultado = subprocess.run(
        ["git", *args], env=_env_sem_git(), check=True, capture_output=True, text=True
    )
    return resultado.stdout


def test_fixture_repo_nao_toca_o_repositorio_do_gatilho(tmp_path_factory: pytest.TempPathFactory) -> None:
    if not shutil.which("git"):
        pytest.skip("git indisponível")
    vitima = tmp_path_factory.mktemp("vitima")
    _git_limpo("-C", str(vitima), "init", "-q", "-b", "main")
    _git_limpo(
        "-C", str(vitima), "-c", "user.email=v@example.invalid", "-c", "user.name=V",
        "commit", "-q", "--allow-empty", "-m", "vitima",
    )
    config = (vitima / ".git" / "config").read_bytes()
    refs = ["-C", str(vitima), "for-each-ref", "--format=%(refname) %(objectname)"]
    antes = _git_limpo(*refs)

    env = _env_sem_git()
    env["GIT_DIR"] = str(vitima / ".git")
    teste = "tests/test_revisao.py::test_encontra_revisao_aberta_em_outra_branch"
    rodada = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", teste],
        cwd=RAIZ,
        env=env,
        capture_output=True,
        text=True,
    )

    assert (vitima / ".git" / "config").read_bytes() == config
    assert _git_limpo(*refs) == antes
    assert rodada.returncode == 0, rodada.stdout + rodada.stderr


def test_encontra_revisao_aberta_em_outra_branch(repo) -> None:
    pasta, git, gravar = repo
    git("switch", "-q", "-c", "chore/governanca-moderna")
    gravar("_modelo.md", "---\nestado: aguardando-revisor\n---\n", "modelo")
    gravar("2027-01-01_governanca-moderna.md", cabecalho(), "abre revisão")
    git("switch", "-q", "main")

    abertas = revisao.revisoes_abertas(pasta)

    assert [r["arquivo"] for r in abertas] == ["docs/revisoes/2027-01-01_governanca-moderna.md"]
    texto = revisao.descrever(abertas[0], {})
    assert "age agora: REVISOR" in texto
    assert "git diff main...chore/governanca-moderna" in texto


def test_revisao_aprovada_nao_aparece(repo) -> None:
    pasta, _, gravar = repo
    gravar("2027-01-01_x.md", cabecalho(estado="aprovado", branch="main"), "aprovada")
    assert revisao.revisoes_abertas(pasta) == []


def test_copia_antiga_em_branch_derivada_nao_reabre_revisao_encerrada(repo) -> None:
    pasta, git, gravar = repo
    nome = "2027-01-01_governanca-moderna.md"
    git("switch", "-q", "-c", "chore/governanca-moderna")
    gravar(nome, cabecalho(), "abre revisão")
    git("branch", "feat/derivada")
    gravar(nome, cabecalho(estado="aprovado"), "aprova")
    git("switch", "-q", "main")
    git("merge", "-q", "--no-ff", "-m", "merge", "chore/governanca-moderna")
    git("branch", "-q", "-D", "chore/governanca-moderna")

    assert revisao.revisoes_abertas(pasta) == []


def test_copia_aberta_com_branch_excluida_aparece_com_aviso(repo) -> None:
    pasta, git, gravar = repo
    git("switch", "-q", "-c", "chore/governanca-moderna")
    gravar("2027-01-01_governanca-moderna.md", cabecalho(), "abre revisão")
    git("branch", "feat/derivada")
    git("switch", "-q", "main")
    git("branch", "-q", "-D", "chore/governanca-moderna")

    abertas = revisao.revisoes_abertas(pasta)

    assert len(abertas) == 1
    assert "não existe" in revisao.descrever(abertas[0], {})


def test_encontra_revisao_com_nome_acentuado(repo) -> None:
    pasta, git, gravar = repo
    git("switch", "-q", "-c", "chore/governanca-moderna")
    gravar("2027-01-01_revisão.md", cabecalho(), "abre revisão")

    abertas = revisao.revisoes_abertas(pasta)

    assert [r["arquivo"] for r in abertas] == ["docs/revisoes/2027-01-01_revisão.md"]


def test_conferencia_extra_e_a_vez_do_revisor() -> None:
    assert revisao.ESTADOS["conferencia-solicitada"] == "REVISOR"
    passo = revisao.proximo_passo({"estado": "conferencia-solicitada", "branch": "feat/x"})
    assert "Conferência extra" in passo
    assert "commit e push" in passo


def test_le_a_copia_do_remoto_quando_a_local_esta_atras(repo, tmp_path_factory: pytest.TempPathFactory) -> None:
    pasta, git, gravar = repo
    nome = "2027-01-01_governanca-moderna.md"
    git("switch", "-q", "-c", "chore/governanca-moderna")
    gravar(nome, cabecalho(), "abre revisão")
    origem = tmp_path_factory.mktemp("origem")
    subprocess.run(["git", "init", "-q", "--bare", str(origem)], env=_env_sem_git(), check=True)
    git("remote", "add", "origin", str(origem))
    git("push", "-q", "origin", "chore/governanca-moderna")

    outra = tmp_path_factory.mktemp("outra")
    subprocess.run(
        ["git", "clone", "-q", "-b", "chore/governanca-moderna", str(origem), str(outra)],
        env=_env_sem_git(),
        check=True,
        capture_output=True,
    )
    (outra / "docs" / "revisoes" / nome).write_text(
        cabecalho(estado="aguardando-autor"), encoding="utf-8"
    )
    revisor = ["git", "-C", str(outra), "-c", "user.email=r@example.invalid", "-c", "user.name=R"]
    revisor += ["-c", f"core.hooksPath={pasta / '.sem-hooks'}"]
    subprocess.run([*revisor, "commit", "-q", "-am", "rodada 1, revisor"], env=_env_sem_git(), check=True)
    subprocess.run([*revisor, "push", "-q"], env=_env_sem_git(), check=True, capture_output=True)

    assert revisao.buscar_remoto(pasta) is None
    [aberta] = revisao.revisoes_abertas(pasta)
    assert aberta["estado"] == "aguardando-autor"
    assert "git pull" in revisao.descrever(aberta, {})

    git("pull", "-q", "origin", "chore/governanca-moderna")
    [aberta] = revisao.revisoes_abertas(pasta)
    assert aberta["estado"] == "aguardando-autor"
    assert "aviso_remoto" not in aberta


def test_encontra_revisao_em_branch_remota_sem_branch_local_e_poda_ao_excluir(
    repo, tmp_path_factory: pytest.TempPathFactory
) -> None:
    pasta, git, gravar = repo
    nome = "2027-01-01_governanca-moderna.md"
    origem = tmp_path_factory.mktemp("origem")
    subprocess.run(["git", "init", "-q", "--bare", str(origem)], env=_env_sem_git(), check=True)
    git("remote", "add", "origin", str(origem))
    git("push", "-q", "origin", "main")

    # Clone do revisor criado antes da branch do autor: possui apenas `main` local e `origin/HEAD`.
    clone = tmp_path_factory.mktemp("clone-revisor")
    subprocess.run(
        ["git", "clone", "-q", str(origem), str(clone)],
        env=_env_sem_git(),
        check=True,
        capture_output=True,
    )
    clone_sem_branch = tmp_path_factory.mktemp("clone-revisor-sem-branch")
    subprocess.run(
        ["git", "clone", "-q", str(origem), str(clone_sem_branch)],
        env=_env_sem_git(),
        check=True,
        capture_output=True,
    )

    # Autor cria a branch de revisão e publica em origin.
    git("switch", "-q", "-c", "chore/governanca-moderna")
    gravar(nome, cabecalho(), "abre revisão")
    git("push", "-q", "origin", "chore/governanca-moderna")

    assert revisao.buscar_remoto(clone) is None
    [aberta] = revisao.revisoes_abertas(clone)
    assert aberta["arquivo"] == f"docs/revisoes/{nome}"
    assert aberta["branch"] == "chore/governanca-moderna"
    assert aberta["estado"] == "aguardando-revisor"
    assert "git switch chore/governanca-moderna" in revisao.descrever(aberta, {})

    # Após criar a branch local a partir da remota, não duplica e limpa o aviso de branch remota.
    subprocess.run(
        ["git", "-C", str(clone), "switch", "-q", "chore/governanca-moderna"],
        env=_env_sem_git(),
        check=True,
    )
    [aberta_local] = revisao.revisoes_abertas(clone)
    assert aberta_local["arquivo"] == f"docs/revisoes/{nome}"
    assert "aviso_remoto" not in aberta_local

    # Em outro clone só com `main`: primeiro vê a remota; após exclusão em origin, fetch --prune poda.
    assert revisao.buscar_remoto(clone_sem_branch) is None
    assert len(revisao.revisoes_abertas(clone_sem_branch)) == 1
    git("push", "-q", "origin", "--delete", "chore/governanca-moderna")
    assert revisao.buscar_remoto(clone_sem_branch) is None
    assert revisao.revisoes_abertas(clone_sem_branch) == []
