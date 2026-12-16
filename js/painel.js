// Mesa de operação de exemplo: o botão "Aprovar" mostra o que acontece, sem dados reais.
document.querySelectorAll(".proposta__aprovar").forEach(function (botao) {
  botao.addEventListener("click", function () {
    if (botao.getAttribute("aria-pressed") === "true") return;
    botao.setAttribute("aria-pressed", "true");
    botao.textContent = "aprovado agora";
  });
});
