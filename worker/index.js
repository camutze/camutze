// Worker do camutze.com. Só /api/status passa por aqui; o resto são os arquivos de public/.
//
// /api/status testa os serviços do servidor de casa e responde, por exemplo:
//   { "atualizado": "16/12/2026 01:10", "servicos": { "https://fotos.camutze.com": true, ... } }
// O resultado fica guardado 1 minuto, para não testar tudo a cada visita.

const SERVICOS = [
  'https://fotos.camutze.com',
  'https://pdf.camutze.com',
  'https://stremio.camutze.com',
  'https://crafty.camutze.com',
];

const CACHE_SEGUNDOS = 60;

// No ar = respondeu com algo abaixo de 500. Redirecionamento (302) também conta,
// porque é o que a tela de login da Cloudflare Access devolve.
async function estaNoAr(url) {
  try {
    const resposta = await fetch(url, { redirect: 'manual', signal: AbortSignal.timeout(8000) });
    return resposta.status < 500;
  } catch {
    return false;
  }
}

function agoraEmBrasilia() {
  return new Date().toLocaleString('pt-BR', {
    timeZone: 'America/Sao_Paulo',
    dateStyle: 'short',
    timeStyle: 'short',
  }).replace(',', '');
}

async function status(request, ctx) {
  const cache = caches.default;
  const chave = new Request(new URL('/api/status', request.url));
  const guardado = await cache.match(chave);
  if (guardado) return guardado;

  const resultados = await Promise.all(SERVICOS.map(estaNoAr));
  const servicos = Object.fromEntries(SERVICOS.map((url, i) => [url, resultados[i]]));

  const resposta = Response.json(
    { atualizado: agoraEmBrasilia(), servicos },
    { headers: { 'Cache-Control': `public, max-age=${CACHE_SEGUNDOS}` } },
  );
  ctx.waitUntil(cache.put(chave, resposta.clone()));
  return resposta;
}

export default {
  async fetch(request, env, ctx) {
    const { pathname } = new URL(request.url);
    if (pathname === '/api/status') return status(request, ctx);
    return env.ASSETS.fetch(request);
  },
};
