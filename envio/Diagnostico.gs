// Recebedor do formulário de diagnóstico do site do Growth OS.
//
// Roda de graça na conta Google do Lucas. Quando alguém pede o diagnóstico no site, guarda as
// respostas como JSON na pasta "Growth OS - diagnósticos" do Drive e manda um e-mail para o
// dono do script com o resumo e o arquivo anexo. Instalação em README.md.
//
// O site lê a resposta: "ok" vira a tela de Recebido; o resto vira a oferta de WhatsApp/e-mail.
// Envio sem consentimento, sem nome/empresa/e-mail, com o campo isca ou maior que 50 KB é ignorado.

const PASTA = "Growth OS - diagnósticos";
const LIMITE = 50000; // caracteres (cerca de 50 KB)
const POR_HORA = 20;  // teto de pedidos por hora, para um robô não esgotar a quota de e-mail

function doPost(e) {
  try {
    const texto = e && e.postData ? e.postData.contents : "";
    if (typeof texto !== "string" || !texto || texto.length > LIMITE) return resposta_("ignorado");
    const dados = JSON.parse(texto);
    if (!dados || dados.consentimento !== true) return resposta_("ignorado");
    if (dados.website) return resposta_("ignorado"); // campo isca: só robô preenche
    if (!dados.nome || !dados.empresa || !dados.email) return resposta_("ignorado");
    if (!dentroDoTeto_()) return resposta_("limite");
    receber_(dados);
    return resposta_("ok");
  } catch (erro) {
    console.error(erro);
    return resposta_("erro");
  }
}

function dentroDoTeto_() {
  const cache = CacheService.getScriptCache();
  const chave = "pedidos-" + Utilities.formatDate(new Date(), "America/Sao_Paulo", "yyyyMMddHH");
  const atual = Number(cache.get(chave) || 0);
  if (atual >= POR_HORA) return false;
  cache.put(chave, String(atual + 1), 3600);
  return true;
}

// O site só mostra "Recebido" quando a resposta é exatamente "ok"; qualquer outra resposta
// faz o site oferecer o envio pelo WhatsApp ou e-mail.
function resposta_(texto) {
  return ContentService.createTextOutput(texto).setMimeType(ContentService.MimeType.TEXT);
}

function pasta_() {
  const it = DriveApp.getFoldersByName(PASTA);
  return it.hasNext() ? it.next() : DriveApp.createFolder(PASTA);
}

function limpo_(valor, tamanho) {
  return String(valor == null ? "" : valor).replace(/[\u0000-\u001f]+/g, " ").trim().slice(0, tamanho || 300);
}

function receber_(dados) {
  const empresa = limpo_(dados.empresa, 60).replace(/[^\p{L}\p{N} _-]/gu, "").trim() || "sem nome";
  const dia = Utilities.formatDate(new Date(), "America/Sao_Paulo", "yyyy-MM-dd");
  const arquivo = pasta_().createFile(
    `diagnostico-${empresa}-${dia}.json`, JSON.stringify(dados, null, 2), "application/json");
  const canais = Array.isArray(dados.canais) ? dados.canais.map(c => limpo_(c, 30)).join(", ") : "";
  const linhas = [
    `${limpo_(dados.nome, 80)} (${empresa}) pediu o diagnóstico.`,
    "",
    `WhatsApp: ${limpo_(dados.whatsapp, 40)}`,
    `E-mail: ${limpo_(dados.email, 120)}`,
    `Site: ${limpo_(dados.site, 200)}`,
    "",
    `Setor: ${limpo_(dados.setor)} · Vende como: ${limpo_(dados.modelo)}`,
    `Faturamento/mês: ${limpo_(dados.faturamento)} · Ticket: ${limpo_(dados.ticket, 20)} · Margem: ${limpo_(dados.margem, 20)}%`,
    `Mídia/mês: ${limpo_(dados.investimento)} · Canais: ${canais} · Quem opera: ${limpo_(dados.operador)}`,
    "",
    `O que mais trava: ${limpo_(dados.trava)}`,
    `Meta de 90 dias: ${limpo_(dados.meta90, 500)}`,
    `Uma coisa a resolver: ${limpo_(dados.uma_coisa, 1000)}`,
    "",
    `Sabe o custo por venda: ${limpo_(dados.sabe_cpa)} · CRM: ${limpo_(dados.usa_crm)} ${limpo_(dados.qual_crm, 60)}`,
    "",
    `Arquivo no Drive: ${arquivo.getUrl()}`,
  ];
  MailApp.sendEmail({
    to: Session.getEffectiveUser().getEmail(),
    subject: `Novo pedido de diagnóstico: ${empresa}`,
    body: linhas.join("\n"),
    attachments: [arquivo.getBlob()],
  });
}
