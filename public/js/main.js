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

// Tag "online"/"offline" nos botões do servidor. O status.json é gerado pelo
// status/verificar.py (GitHub Actions, de hora em hora). Se falhar, os botões ficam sem tag.
async function mostrarStatus() {
  try {
    const resposta = await fetch('/status.json', { cache: 'no-store' });
    if (!resposta.ok) return;
    const { atualizado, servicos } = await resposta.json();

    for (const link of document.querySelectorAll('.servicos .link')) {
      const url = new URL(link.href).origin;
      if (!(url in servicos)) continue;

      const tag = document.createElement('span');
      const online = servicos[url];
      tag.className = online ? 'tag online' : 'tag offline';
      tag.textContent = online ? 'online' : 'offline';
      tag.title = `Verificado em ${atualizado}`;
      link.querySelector('.text b').append(tag);
    }
  } catch {
    // Sem status: a página funciona igual.
  }
}

mostrarStatus();
