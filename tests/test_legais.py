CNPJ = "51.926.389/0001-31"
ESCOPOS = ["adwords", "datamanager", "ads_management", "ads_read", "business_management",
           "pages_read_engagement", "pages_show_list"]


def test_privacidade_tem_escopos(servidor, pagina):
    pagina.goto(servidor + "/privacidade/")
    texto = pagina.inner_text("main")
    for termo in ESCOPOS + ["Limited Use", "LGPD", CNPJ, "16/12/2026"]:
        assert termo in texto, termo


def test_termos_tem_cnpj(servidor, pagina):
    pagina.goto(servidor + "/termos/")
    texto = pagina.inner_text("main")
    assert CNPJ in texto and "16/12/2026" in texto
