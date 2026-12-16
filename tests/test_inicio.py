ROTULO = "Exemplo ilustrativo, com dados do laboratório de testes."


def test_titulo_principal(servidor, pagina):
    pagina.goto(servidor + "/")
    assert " ".join(pagina.inner_text("h1").split()) == "Mais clientes. A mesma profundidade em cada um."


def test_cta_leva_ao_diagnostico(servidor, pagina):
    pagina.goto(servidor + "/")
    hrefs = pagina.eval_on_selector_all("a.btn--prim", "els => els.map(e => e.getAttribute('href'))")
    assert hrefs, "nenhum botão principal"
    assert all(h == "/diagnostico/" for h in hrefs), hrefs


def test_rotulo_ilustrativo(servidor, pagina):
    pagina.goto(servidor + "/")
    assert ROTULO in pagina.inner_text(".painel")


def test_reduced_motion(servidor, navegador):
    ctx = navegador.new_context(reduced_motion="reduce")
    pg = ctx.new_page()
    pg.goto(servidor + "/")
    nome = pg.eval_on_selector(".grafico__linha", "e => getComputedStyle(e).animationName")
    ctx.close()
    assert nome == "none"


def test_foto_tem_alt(servidor, pagina):
    pagina.goto(servidor + "/")
    alt = pagina.get_attribute("#quem img", "alt")
    assert alt and "Lucas" in alt


def test_ancoras_existem(servidor, pagina):
    pagina.goto(servidor + "/")
    for ancora in ["metodo", "quem", "formas", "diagnostico", "perguntas"]:
        assert pagina.locator(f"#{ancora}").count() == 1, ancora
