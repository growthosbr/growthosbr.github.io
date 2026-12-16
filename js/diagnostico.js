// Formulário do diagnóstico: 5 etapas, rascunho no navegador, envio para o Apps Script.
// A URL do Apps Script entra em ENDPOINT depois da instalação (ver envio/README.md).
const ENDPOINT = "https://script.google.com/macros/s/AKfycbyIjMzqC7HgLq9gU4Xbg06SG4O2dYXV93kGvUk7cMLhEXW3GfdldM3ctREdOnxUayt9/exec";
const WHATSAPP = "5511986868794";
const EMAIL = "mcc.lucas.cyrillo@gmail.com";
const CHAVE = "gos-diagnostico-v1";
const TOTAL = 5;

function destino() {
  return window.GOS_ENDPOINT !== undefined ? window.GOS_ENDPOINT : ENDPOINT;
}

function montarResumo(dados) {
  const d = dados || {};
  const canais = Array.isArray(d.canais) ? d.canais.join(", ") : d.canais;
  const linhas = [
    d.nome && "Nome: " + d.nome,
    d.empresa && "Empresa: " + d.empresa,
    d.whatsapp && "WhatsApp: " + d.whatsapp,
    d.email && "E-mail: " + d.email,
    d.site && "Site: " + d.site,
    d.setor && "Setor: " + d.setor,
    d.modelo && "Como vende: " + d.modelo,
    d.faturamento && "Faturamento/mês: " + d.faturamento,
    d.ticket && "Ticket médio: R$ " + d.ticket,
    d.margem && "Margem: " + d.margem + "%",
    d.investimento && "Mídia/mês: " + d.investimento,
    canais && "Canais: " + canais,
    d.operador && "Quem opera: " + d.operador,
    d.trava && "O que mais trava: " + d.trava,
    d.meta90 && "Meta de 90 dias: " + d.meta90,
    d.uma_coisa && "Uma coisa a resolver: " + d.uma_coisa,
    d.sabe_cpa && "Sabe o custo por venda: " + d.sabe_cpa,
    d.usa_crm && "Usa CRM: " + d.usa_crm + (d.qual_crm ? " (" + d.qual_crm + ")" : ""),
  ];
  const preenchidas = linhas.filter(function (l) { return typeof l === "string" && l !== ""; });
  return ["Olá! Acabei de pedir o diagnóstico do Growth OS.", ""].concat(preenchidas).join("\n");
}

function linkWhatsApp(dados) {
  return "https://wa.me/" + WHATSAPP + "?text=" + encodeURIComponent(montarResumo(dados));
}

function linkEmail(dados) {
  return "mailto:" + EMAIL + "?subject=" + encodeURIComponent("Diagnóstico Growth OS: " + ((dados && dados.empresa) || ""))
    + "&body=" + encodeURIComponent(montarResumo(dados));
}

function enviar(dados) {
  const url = destino();
  if (!url) return Promise.resolve(false);
  const corpo = Object.assign({ versao: 1, enviado_em: new Date().toISOString() }, dados);
  const controle = typeof AbortController === "function" ? new AbortController() : null;
  const limite = controle ? setTimeout(function () { controle.abort(); }, 30000) : null;
  // Pedido simples (text/plain, sem cabeçalho extra): o Apps Script responde "ok" e a resposta
  // é legível. Qualquer outra coisa (erro, página de login, quota) conta como falha.
  return fetch(url, {
    method: "POST",
    headers: { "Content-Type": "text/plain;charset=utf-8" },
    body: JSON.stringify(corpo),
    signal: controle ? controle.signal : undefined,
  }).then(function (r) {
    if (!r.ok) return false;
    return r.text().then(function (t) { return t.trim() === "ok"; });
  }).catch(function () { return false; })
    .finally(function () { if (limite) clearTimeout(limite); });
}

(function () {
  const form = document.getElementById("form-diag");
  if (!form) return;
  const etapas = Array.prototype.slice.call(form.querySelectorAll("fieldset[data-etapa]"));
  const barra = document.getElementById("progresso-barra");
  const textoProgresso = document.getElementById("progresso-texto");
  const falha = document.getElementById("falha");
  const recebido = document.getElementById("recebido");
  let etapa = 1;

  function ler() {
    const dados = {};
    Array.prototype.forEach.call(form.elements, function (el) {
      if (!el.name || el.name === "website") return;
      if (el.type === "checkbox" && el.name === "canais") {
        dados.canais = dados.canais || [];
        if (el.checked) dados.canais.push(el.value);
      } else if (el.type === "checkbox") {
        dados[el.name] = el.checked;
      } else if (el.type === "radio") {
        if (el.checked) dados[el.name] = el.value;
        else if (!(el.name in dados)) dados[el.name] = "";
      } else {
        dados[el.name] = el.value.trim();
      }
    });
    return dados;
  }

  function escrever(dados) {
    Array.prototype.forEach.call(form.elements, function (el) {
      if (!el.name || !(el.name in dados)) return;
      const v = dados[el.name];
      if (el.type === "checkbox" && Array.isArray(v)) el.checked = v.indexOf(el.value) !== -1;
      else if (el.type === "checkbox") el.checked = !!v;
      else if (el.type === "radio") el.checked = el.value === v;
      else el.value = v == null ? "" : v;
    });
  }

  function salvar() {
    try { localStorage.setItem(CHAVE, JSON.stringify({ etapa: etapa, dados: ler() })); } catch (e) { /* navegador sem armazenamento */ }
  }

  function mostrar(n, focar) {
    etapa = Math.min(Math.max(n, 1), TOTAL);
    etapas.forEach(function (f) { f.hidden = Number(f.dataset.etapa) !== etapa; });
    const atual = etapas[etapa - 1];
    barra.style.width = (etapa / TOTAL * 100) + "%";
    textoProgresso.textContent = "Etapa " + etapa + " de " + TOTAL + " · " + atual.dataset.titulo;
    if (focar) {
      const primeiro = atual.querySelector("input, select, textarea");
      if (primeiro) primeiro.focus();
    }
  }

  function erro(nome, mensagem) {
    const caixa = document.getElementById("erro-" + nome);
    const campos = form.querySelectorAll("[name='" + nome + "']");
    Array.prototype.forEach.call(campos, function (c) {
      if (mensagem) { c.setAttribute("aria-invalid", "true"); c.setAttribute("aria-describedby", "erro-" + nome); }
      else { c.removeAttribute("aria-invalid"); c.removeAttribute("aria-describedby"); }
    });
    if (caixa) caixa.textContent = mensagem || "";
  }

  function validar(fieldset, incluirConsentimento) {
    let primeiroErro = null;
    const vistos = {};
    Array.prototype.forEach.call(fieldset.querySelectorAll("[name]"), function (el) {
      if (vistos[el.name]) return;
      vistos[el.name] = true;
      let ok = true;
      if (el.type === "radio") {
        if (el.required) ok = !!fieldset.querySelector("[name='" + el.name + "']:checked");
      } else if (el.name === "consentimento") {
        if (!incluirConsentimento) return;
        ok = el.checked;
      } else if (el.name === "whatsapp") {
        ok = el.value.replace(/\D/g, "").length >= 10;
      } else if (el.type !== "checkbox") {
        ok = el.checkValidity() && (!el.required || el.value.trim() !== "");
      }
      erro(el.name, ok ? "" : el.dataset.erro || "Preencha este campo.");
      if (!ok && !primeiroErro) primeiroErro = el;
    });
    if (primeiroErro) primeiroErro.focus();
    return !primeiroErro;
  }

  function aplicarLinks(raiz, dados) {
    Array.prototype.forEach.call(raiz.querySelectorAll("a.whatsapp"), function (a) { a.href = linkWhatsApp(dados); });
    Array.prototype.forEach.call(raiz.querySelectorAll("a.email"), function (a) { a.href = linkEmail(dados); });
  }

  form.addEventListener("input", function (ev) {
    if (ev.target.name) erro(ev.target.name, "");
    salvar();
  });
  form.addEventListener("change", salvar);

  Array.prototype.forEach.call(form.querySelectorAll("[data-voltar]"), function (b) {
    b.addEventListener("click", function () { mostrar(etapa - 1, true); salvar(); });
  });

  let enviando = false;
  form.addEventListener("submit", function (ev) {
    ev.preventDefault();
    const atual = etapas[etapa - 1];
    if (etapa < TOTAL) {
      if (!validar(atual, false)) return;
      mostrar(etapa + 1, true);
      salvar();
      return;
    }
    if (enviando || !validar(atual, true)) return;
    enviando = true;
    const botao = document.getElementById("enviar");
    botao.disabled = true;
    botao.textContent = "Enviando…";
    falha.hidden = true;
    const dados = ler();
    dados.website = form.elements.website ? form.elements.website.value : "";
    enviar(dados).then(function (ok) {
      enviando = false;
      botao.disabled = false;
      botao.textContent = "Pedir diagnóstico";
      if (ok) {
        try { localStorage.removeItem(CHAVE); } catch (e) { /* sem armazenamento */ }
        aplicarLinks(recebido, dados);
        form.hidden = true;
        recebido.hidden = false;
        recebido.focus();
      } else {
        salvar();
        aplicarLinks(falha, dados);
        falha.hidden = false;
        falha.focus();
      }
    });
  });

  let salvo = null;
  try { salvo = JSON.parse(localStorage.getItem(CHAVE) || "null"); } catch (e) { salvo = null; }
  if (salvo && salvo.dados) {
    escrever(salvo.dados);
    mostrar(Number(salvo.etapa) || 1, false);
  } else {
    mostrar(1, false);
  }
})();
