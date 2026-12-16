# Recebedor do diagnóstico (Google Apps Script)

O formulário em `/diagnostico/` manda as respostas para este script. Ele grava um JSON na pasta
"Growth OS - diagnósticos" do seu Drive e manda um e-mail para você. Custa zero.

Até o `ENDPOINT` ser preenchido, o formulário não finge que enviou: mostra a mensagem de falha
com os botões de WhatsApp e e-mail, que já levam as respostas.

## Instalar (uma vez, uns 5 minutos)

1. Entre em https://script.google.com com a conta mcc.lucas.cyrillo@gmail.com e clique em
   **Novo projeto**. Dê o nome "Growth OS - diagnóstico".
2. Apague o conteúdo de `Código.gs` e cole o conteúdo de `Diagnostico.gs`. Salve.
3. **Implantar → Nova implantação →** tipo **App da Web**.
   - Executar como: **Eu**.
   - Quem pode acessar: **Qualquer pessoa**.
4. Autorize quando o Google pedir (Drive e Gmail, só na sua conta).
5. Copie a URL do app da Web (termina em `/exec`).
6. Em `js/diagnostico.js`, troque `const ENDPOINT = "";` pela URL entre aspas. Faça commit e push.

## Testar

Peça um diagnóstico de teste no site. Em segundos deve chegar um e-mail "Novo pedido de
diagnóstico" e aparecer o arquivo na pasta do Drive.

## Mudou o script?

Use **Implantar → Gerenciar implantações → editar → Nova versão**. Assim a URL continua a mesma.
Se criar uma implantação nova, a URL muda: troque também o `ENDPOINT`. Enquanto a URL estiver
errada, o site não finge sucesso: oferece WhatsApp e e-mail.
