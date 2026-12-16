import json
import urllib.parse

CHAVE = "gos-diagnostico-v1"


def abrir(pagina, servidor, endpoint=None):
    if endpoint is not None:
        pagina.add_init_script(f"window.GOS_ENDPOINT = {json.dumps(endpoint)};")
    pagina.goto(servidor + "/diagnostico/")


def etapa_visivel(pagina):
    return pagina.eval_on_selector("fieldset:not([hidden])", "e => Number(e.dataset.etapa)")


def preencher_tudo(pagina):
    pagina.fill("#nome", "Ana Souza")
    pagina.fill("#empresa", "Loja & Cia")
    pagina.fill("#site", "lojaecia.com.br")
    pagina.fill("#whatsapp", "11 99999-0000")
    pagina.fill("#email", "ana@lojaecia.com.br")
    pagina.click("text=Continuar")
    pagina.select_option("#setor", "Moda e acessórios")
    pagina.check("input[name=modelo][value='Loja online']")
    pagina.select_option("#faturamento", index=2)
    pagina.fill("#ticket", "180")
    pagina.fill("#margem", "40")
    pagina.click("fieldset[data-etapa='2'] >> text=Continuar")
    pagina.select_option("#investimento", index=2)
    pagina.check("input[name=canais][value='Meta']")
    pagina.check("input[name=canais][value='Google']")
    pagina.check("input[name=operador][value='Agência']")
    pagina.click("fieldset[data-etapa='3'] >> text=Continuar")
    pagina.check("input[name=trava][value='Custo por venda alto']")
    pagina.fill("#meta90", "Dobrar vendas")
    pagina.fill("#uma_coisa", "Saber o que dá lucro\nde verdade")
    pagina.click("fieldset[data-etapa='4'] >> text=Continuar")
    pagina.check("input[name=sabe_cpa][value='Mais ou menos']")
    pagina.check("input[name=usa_crm][value='Sim']")
    pagina.fill("#qual_crm", "RD Station")


def test_etapa_exige_obrigatorios(servidor, pagina):
    abrir(pagina, servidor)
    pagina.click("text=Continuar")
    assert etapa_visivel(pagina) == 1
    assert pagina.inner_text("#erro-nome").strip()
    assert pagina.get_attribute("#nome", "aria-invalid") == "true"


def test_enter_avanca_etapa(servidor, pagina):
    abrir(pagina, servidor)
    pagina.fill("#nome", "Ana")
    pagina.fill("#empresa", "Loja")
    pagina.fill("#site", "loja.com")
    pagina.fill("#whatsapp", "11 99999-0000")
    pagina.fill("#email", "ana@loja.com")
    pagina.press("#email", "Enter")
    assert etapa_visivel(pagina) == 2


def test_rascunho_sobrevive_recarga(servidor, pagina):
    abrir(pagina, servidor)
    pagina.fill("#nome", "Ana")
    pagina.fill("#empresa", "Loja")
    pagina.fill("#site", "loja.com")
    pagina.fill("#whatsapp", "11 99999-0000")
    pagina.fill("#email", "ana@loja.com")
    pagina.click("text=Continuar")
    pagina.reload()
    assert etapa_visivel(pagina) == 2
    pagina.click("fieldset[data-etapa='2'] >> text=Voltar")
    assert pagina.input_value("#empresa") == "Loja"


def test_consentimento_obrigatorio(servidor, pagina):
    abrir(pagina, servidor, servidor + "/__teste/ok")
    preencher_tudo(pagina)
    pagina.click("text=Pedir diagnóstico")
    assert pagina.is_hidden("#recebido")
    assert pagina.inner_text("#erro-consentimento").strip()


def test_envio_ok(servidor, pagina):
    abrir(pagina, servidor, servidor + "/__teste/ok")
    preencher_tudo(pagina)
    pagina.check("#consentimento")
    pagina.click("text=Pedir diagnóstico")
    pagina.wait_for_selector("#recebido:not([hidden])")
    assert "Recebido" in pagina.inner_text("#recebido")
    href = pagina.get_attribute("#recebido a.whatsapp", "href")
    assert href.startswith("https://wa.me/5511986868794?text=")
    assert pagina.evaluate(f"localStorage.getItem('{CHAVE}')") is None


def test_envio_falha(servidor, pagina):
    for endpoint in ["", "http://127.0.0.1:9/fora"]:
        abrir(pagina, servidor, endpoint)
        pagina.evaluate("localStorage.clear()")
        pagina.reload()
        preencher_tudo(pagina)
        pagina.check("#consentimento")
        pagina.click("text=Pedir diagnóstico")
        pagina.wait_for_selector("#falha:not([hidden])")
        texto = pagina.inner_text("#falha")
        assert "Não conseguimos enviar" in texto
        assert pagina.is_hidden("#recebido")
        hrefs = pagina.eval_on_selector_all("#falha a", "els => els.map(e => e.href)")
        assert any(h.startswith("https://wa.me/5511986868794?text=") for h in hrefs)
        assert any(h.startswith("mailto:mcc.lucas.cyrillo@gmail.com") for h in hrefs)
        assert pagina.evaluate(f"localStorage.getItem('{CHAVE}')") is not None


def test_resumo_codificado(servidor, pagina):
    abrir(pagina, servidor)
    link = pagina.evaluate(
        "linkWhatsApp({nome: 'Ana', empresa: 'Loja & Cia', uma_coisa: 'ação\\nnova'})"
    )
    texto = link.split("?text=", 1)[1]
    assert "&" not in texto and "\n" not in texto and " " not in texto
    decodificado = urllib.parse.unquote(texto)
    assert "Loja & Cia" in decodificado and "ação\nnova" in decodificado
