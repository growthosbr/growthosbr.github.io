import re
import urllib.request

import pytest

from conftest import PAGINAS, RAIZ

# A lista fica fora do repositório público: tests/proibidos.local.txt (no .gitignore), um termo por linha.
ARQ_PROIBIDOS = RAIZ / "tests" / "proibidos.local.txt"
EXTENSOES = {".html", ".js", ".css", ".svg", ".xml", ".txt", ".md", ".gs"}
CNPJ = "51.926.389/0001-31"
RODAPE = "LMCYRILLO Serviços em Tecnologia da Informação · CNPJ 51.926.389/0001-31 · São Paulo, SP"


@pytest.mark.parametrize("caminho", PAGINAS)
def test_paginas_respondem_200(servidor, caminho):
    with urllib.request.urlopen(servidor + caminho) as r:
        assert r.status == 200
        assert 'lang="pt-BR"' in r.read().decode("utf-8")


def test_sem_termos_proibidos():
    if not ARQ_PROIBIDOS.exists():
        pytest.skip("lista local de termos proibidos ausente")
    PROIBIDOS = [l.strip().lower() for l in ARQ_PROIBIDOS.read_text(encoding="utf-8").splitlines() if l.strip()]
    achados = []
    for arq in RAIZ.rglob("*"):
        if arq.suffix not in EXTENSOES or "tests" in arq.parts or ".superpowers" in arq.parts or ".git" in arq.parts:
            continue
        texto = arq.read_text(encoding="utf-8").lower()
        for termo in PROIBIDOS:
            if re.search(r"(?<![a-z])" + re.escape(termo) + r"(?![a-z])", texto):
                achados.append(f"{arq.relative_to(RAIZ)}: {termo}")
    assert not achados, achados


@pytest.mark.parametrize("caminho", PAGINAS)
@pytest.mark.parametrize("largura", [390, 768, 1024, 1440])
def test_sem_rolagem_horizontal(servidor, pagina, caminho, largura):
    pagina.set_viewport_size({"width": largura, "height": 900})
    pagina.goto(servidor + caminho)
    sobra = pagina.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
    assert sobra <= 0


@pytest.mark.parametrize("caminho", PAGINAS)
def test_rodape_tem_cnpj(servidor, pagina, caminho):
    pagina.goto(servidor + caminho)
    assert RODAPE in pagina.inner_text("footer")
