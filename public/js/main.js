// Botões "Copiar" (e-mail, nick do Valorant...). O texto vem do data-copiar.
// Sem área de transferência (navegador antigo ou sem HTTPS), eles somem.
for (const botao of document.querySelectorAll('.copiar')) {
  if (!navigator.clipboard) continue;
  const rotulo = botao.textContent;
  botao.hidden = false;
  botao.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(botao.dataset.copiar);
      botao.textContent = 'Copiado';
    } catch {
      botao.textContent = 'Não deu para copiar';
    }
    setTimeout(() => { botao.textContent = rotulo; }, 2000);
  });
}
