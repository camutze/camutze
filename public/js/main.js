// Botão "Copiar e-mail". Sem área de transferência (navegador antigo ou sem HTTPS), ele some.
const botao = document.getElementById('copiar-email');

if (botao && navigator.clipboard) {
  botao.hidden = false;
  botao.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(botao.dataset.email);
      botao.textContent = 'E-mail copiado';
    } catch {
      botao.textContent = 'Não deu para copiar';
    }
    setTimeout(() => { botao.textContent = 'Copiar e-mail'; }, 2000);
  });
}
