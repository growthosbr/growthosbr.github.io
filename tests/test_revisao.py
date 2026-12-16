import json
from pathlib import Path

from conftest import RAIZ
from test_diagnostico import abrir, etapa_visivel, preencher_tudo


def test_lista_proibida_fora_do_repositorio():
    local = RAIZ / "tests" / "proibidos.local.txt"
    termos = [l.strip().lower() for l in local.read_text(encoding="utf-8").splitlines() if l.strip()] if local.exists() else []
    for arq in (RAIZ / "tests").glob("*.py"):
        texto = arq.read_text(encoding="utf-8").lower()
        for termo in termos:
            assert f'"{termo}"' not in texto, (arq.name, termo)


def test_foco_visivel_no_rodape(servidor, pagina):
    pagina.goto(servidor + "/")
    pagina.focus("footer a")
    cor = pagina.eval_on_selector("footer a", "e => getComputedStyle(e).outlineColor")
    assert cor == "rgb(255, 204, 0)"


def test_foco_visivel_no_campo(servidor, pagina):
    abrir(pagina, servidor)
    pagina.focus("#nome")
    pagina.keyboard.press("Shift+Tab")
    pagina.keyboard.press("Tab")
    cor = pagina.eval_on_selector("#nome", "e => getComputedStyle(e).outlineColor")
    assert cor == "rgb(15, 17, 16)"


def test_envio_erro_http_mostra_falha(servidor, pagina):
    abrir(pagina, servidor, servidor + "/__teste/erro")
    preencher_tudo(pagina)
    pagina.check("#consentimento")
    pagina.click("text=Pedir diagnóstico")
    pagina.wait_for_selector("#falha:not([hidden])")
    assert pagina.is_hidden("#recebido")


def test_whatsapp_invalido_bloqueia(servidor, pagina):
    abrir(pagina, servidor)
    pagina.fill("#nome", "Ana")
    pagina.fill("#empresa", "Loja")
    pagina.fill("#whatsapp", "abc")
    pagina.fill("#email", "ana@loja.com")
    pagina.click("text=Continuar")
    assert etapa_visivel(pagina) == 1
    assert pagina.inner_text("#erro-whatsapp").strip()


def test_resumo_tem_todos_os_campos(servidor, pagina):
    abrir(pagina, servidor)
    dados = {"nome": "Ana", "email": "ana@x.com", "whatsapp": "11 99999-0000", "ticket": "180",
             "margem": "40", "sabe_cpa": "Não", "usa_crm": "Sim", "qual_crm": "Pipedrive"}
    resumo = pagina.evaluate(f"montarResumo({json.dumps(dados)})")
    for v in dados.values():
        assert v in resumo, v


def test_inicio_explica_o_aplicativo(servidor, pagina):
    pagina.goto(servidor + "/")
    texto = pagina.text_content("#perguntas")
    assert "Google Ads" in texto and "Meta" in texto
    assert pagina.locator("#perguntas a[href='/privacidade/']").count() >= 1


def test_privacidade_tem_exclusao_e_protecao(servidor, pagina):
    pagina.goto(servidor + "/privacidade/")
    assert pagina.locator("#exclusao").count() == 1
    assert "criptograf" in pagina.inner_text("main")
