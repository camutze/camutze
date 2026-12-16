# Plano: site pessoal em camutze.com

Este repositório tem dois papéis:

1. **Perfil do GitHub.** Como o repositório se chama `camutze/camutze`, o `README.md` da raiz aparece na página inicial de github.com/camutze. Ele fica curto e sem enfeite.
2. **Site pessoal.** Os arquivos em `public/` viram o site de `camutze.com`, publicado na Cloudflare.

Este arquivo é o plano. Quando o site estiver pronto, ele pode virar `docs/` ou ser apagado.

## O que o site precisa ter

Uma página só, no estilo da página "desenvolvedor" da La Bolaria (`la-bolaria/public/pages/desenvolvedor.html`): um cartão no meio da tela, nome, uma frase e uma lista de botões redondos com ícone, título e endereço.

Ordem dos blocos:

1. Foto (opcional) e nome: **Carlos Mutzenberg**.
2. Uma ou duas frases em primeira pessoa. Exemplo: "Estudo Ciência da Computação na UFPR e trabalho com suporte de TI. Aqui ficam os serviços que rodam no meu servidor de casa."
3. **Meus serviços** — um botão por subdomínio (ver tabela abaixo).
4. **Contato** — GitHub, LinkedIn, e-mail (com o botão "Copiar e-mail" que já existe na La Bolaria).
5. Página **Sobre** (`/sobre`), informal: origem (MST, Assentamento 08 de Abril, Jardim Alegre - PR), Valorant, Corinthians, carro antigo, moto, viagem. Sem currículo.

O que muda em relação à página da La Bolaria:

- Tirar a paleta verde/dourada da confeitaria. Usar uma cor só de destaque e o resto em cinza/branco (com modo escuro via `prefers-color-scheme`).
- Tirar Playfair Display. Usar a fonte do sistema (`system-ui`) ou uma só fonte do Google Fonts.
- Manter: botões em pílula, ícone em SVG inline, seta `↗` para link externo, foco visível no teclado, `prefers-reduced-motion`.

## Subdomínios (botões)

Levantado na Cloudflare em 16/12/2026. Todos os subdomínios são CNAME para o mesmo túnel (`a05f64c6-…cfargotunnel.com`), ou seja, rodam no servidor de casa.

Entram no site:

| Subdomínio | O que é | Ícone | Situação em 16/12 |
|---|---|---|---|
| fotos.camutze.com | Fotos | câmera | no ar |
| pdf.camutze.com | Stirling PDF | arquivo | no ar |
| stremio.camutze.com | Stremio | play | no ar |
| crafty.camutze.com | Crafty (servidor de Minecraft) | cubo | fora do ar (502) |

Ficam fora (por enquanto): `admin`, `metube`, `spotify` (fora do ar, 502).

Como achar a lista:

- **Painel:** dash.cloudflare.com → camutze.com → **DNS → Records**. Cada registro `A`, `AAAA` ou `CNAME` com nome diferente de `@` e `www` é um subdomínio.
- **Se os serviços rodam no homelab via túnel:** **Zero Trust → Networks → Tunnels** → o túnel → aba **Public Hostname**. Lá aparece também para qual serviço local cada subdomínio aponta.
- **Pela linha de comando**, com um token só de leitura de DNS (criar em *My Profile → API Tokens*, permissão `Zone.DNS:Read`; não colocar o token no Git):

  ```sh
  curl -s "https://api.cloudflare.com/client/v4/zones/$ZONE_ID/dns_records?per_page=100" \
    -H "Authorization: Bearer $CF_TOKEN" | jq -r '.result[] | "\(.type)\t\(.name)"'
  ```

Os botões são para uso meu, então painéis de administração (CasaOS etc.) também entram. Como a página é pública, esses serviços ficam atrás do **Cloudflare Access** (Zero Trust → Access → Applications, regra "só meu e-mail"): quem não for eu cai numa tela de login da Cloudflare antes de chegar no serviço.

Ícones: contatos em SVG inline (traço no estilo Lucide). Serviços com a logo de cada app, em `public/img/apps/`, baixadas do repositório [dashboard-icons](https://github.com/homarr-labs/dashboard-icons). As logos são marcas dos próprios projetos.

## Tela de login da Cloudflare (Access)

Serviços a proteger: `admin`, `metube`, `crafty`, `pdf`. Para fotos e Stremio, decidir se o login próprio de cada um basta.

1. dash.cloudflare.com → **Zero Trust**. Na primeira vez pede um nome de equipe (ex.: `camutze`) e o plano **Free** (até 50 usuários). Pode pedir um cartão, mesmo no Free.
2. **Settings → Authentication → Login methods**: deixar **One-time PIN** (código por e-mail). Dá para somar "Entrar com Google" depois.
3. **Access → Applications → Add an application → Self-hosted**:
   - nome: `Homelab`;
   - domínios: `admin.camutze.com`, `metube.camutze.com`, `crafty.camutze.com`, `pdf.camutze.com` (uma aplicação aceita vários);
   - duração da sessão: 1 mês, para não pedir código toda hora.
4. Política: ação **Allow**, regra **Emails** = o meu e-mail.
5. Testar numa aba anônima: tem que aparecer a tela da Cloudflare pedindo o e-mail.

Observações:

- O login fica *antes* do serviço; a senha de cada serviço continua valendo.
- Apps de celular (Immich, Stremio etc.) não passam pela tela de login no navegador. Por isso fotos e Stremio ficam de fora no começo.
- Se o status do homelab no GitHub testar um serviço protegido, ele vê o redirecionamento para o login (302), não o serviço. Para esses, contar 302 como "no ar".

## Estrutura de arquivos

```
README.md                  perfil do GitHub (com a tabela de status)
PLANO.md                   este arquivo
package.json               só o wrangler, para publicar
wrangler.toml              configuração da Cloudflare
public/                    tudo o que vai para camutze.com
  index.html               página inicial
  sobre.html               página sobre mim (abre em /sobre)
  css/style.css            estilos
  js/main.js               "Copiar e-mail"
  img/favicon.svg
status/
  servicos.json            lista dos serviços testados
  verificar.py             testa cada serviço e reescreve a tabela do README
.github/workflows/
  status.yml               roda o verificar.py de hora em hora
```

Sem framework, sem build. Os botões ficam escritos direto no HTML: a página funciona mesmo sem JavaScript.

## Etapas de desenvolvimento

Um commit por etapa, mensagens curtas em português.

1. **Documentação:** perfil do GitHub (`README.md`) e este plano.
2. **Configuração:** `.gitignore`, `package.json` com o wrangler e `wrangler.toml`.
3. **Estrutura da página:** `public/index.html` com nome, apresentação e contatos, já ligando `css/` e `js/`.
4. **Estilo base:** cartão central, tipografia, botões em pílula.
5. **Botões dos serviços:** fotos, pdf, Stremio e Crafty, com ícones SVG.
6. **Modo escuro e movimento reduzido.**
7. **Copiar e-mail:** `js/main.js`.
8. **Favicon.**
9. **Status do homelab:** `status/servicos.json` e `status/verificar.py`.
10. **Tabela no README:** marcadores no perfil e primeira execução do script.
11. **GitHub Actions:** `.github/workflows/status.yml`.
12. **Publicação:** `npx wrangler login` na conta pessoal e `npx wrangler deploy` (feito por mim, à mão).

## Publicação na Cloudflare

Mesmo caminho da La Bolaria, mas mais simples: só arquivos estáticos, sem Worker com código, sem D1 e sem R2.

`wrangler.toml`:

```toml
name = "camutze"
compatibility_date = "2026-12-15"

[assets]
directory = "public"

routes = [
  { pattern = "camutze.com", custom_domain = true },
  { pattern = "www.camutze.com", custom_domain = true },
]
```

Passos:

1. `npm i -D wrangler` e `npx wrangler login` (abre o navegador na conta pessoal da Cloudflare).
2. Testar local: `npx wrangler dev` → http://localhost:8787.
3. Publicar: `npx wrangler deploy`. Na primeira vez a Cloudflare cria os registros DNS de `camutze.com` e `www` sozinha. Se já existir um registro para `@` ou `www`, apagar antes (ver o que é primeiro).
4. Opcional: ligar **Workers Builds** no painel apontando para este repositório, para publicar a cada `git push` na `main`.

Alternativa igualmente boa: Cloudflare Pages ligado ao repositório, pasta de saída `public`, sem comando de build.

## Perfil do GitHub (README.md)

Regras para o README da raiz:

- Três a cinco linhas sobre mim, em primeira pessoa, com coisas concretas (UFPR, suporte de TI, aulas, homelab).
- Links: site, LinkedIn, e-mail.
- Um projeto em destaque com uma frase (La Bolaria).
- Sem parede de badges, sem cards de estatística, sem gif, sem "contador de visitas".

Também no GitHub:

- Fixar (pin) os repositórios que valem a pena: `la-bolaria` e os que eu escolher da faculdade.
- Dar a cada repositório fixado uma descrição de uma linha e um README que diga o que é e como rodar.
- Preencher bio, local (Curitiba) e o site `camutze.com` no perfil.

### Status do homelab no perfil

Uma tarefa do GitHub Actions roda de hora em hora, testa cada subdomínio público e reescreve uma tabela no `README.md` entre os marcadores `<!-- status:inicio -->` e `<!-- status:fim -->`.

- A lista de serviços fica num arquivo só (`servicos.json`), usado pelos botões do site e pela tabela.
- Cada serviço tem `"publico": true/false`; painéis de administração ficam fora da tabela.
- O script é curto (Python ou shell com `curl`), sem dependências.
- O commit automático só acontece quando algum status muda, para não encher o histórico.
- Depois: a mesma informação vira uma bolinha verde ou vermelha em cada botão do site.

## Para não parecer feito por IA

O que costuma denunciar:

- Frases genéricas: "apaixonado por tecnologia", "transformando ideias em soluções", "sempre aprendendo". Trocar por fatos: o que fiz, onde, para quem.
- Degradê roxo/azul, vidro fosco, cartões flutuando, partículas, digitação animada no título.
- Emoji em todo título, ícone em todo parágrafo, seções de "Skills" com barra de porcentagem.
- Texto longo demais. A página inteira cabe na tela do celular sem rolar muito.

O que ajuda:

- Escrever o texto eu mesmo, do jeito que eu falaria.
- Foto real minha, ou nenhuma.
- Um detalhe pessoal (o homelab, o site da minha irmã) vale mais que uma lista de tecnologias.
- Poucas cores, poucas animações (só a de entrada do cartão, como na La Bolaria).

## Tarefas

- [x] Levantar os subdomínios na Cloudflare e preencher a tabela.
- [x] Decidir quais aparecem no site.
- [ ] Colocar o Cloudflare Access no admin (precisa de chave com "Access: Apps and Policies → Edit").
- [ ] Depois, avaliar Access em metube, crafty e pdf.
- [x] Escolher a cor de destaque (ciano, `#0e7490`). Foto: ainda não.
- [x] Escrever o texto da apresentação.
- [x] Montar `public/index.html` a partir da página desenvolvedor da La Bolaria.
- [x] Favicon em SVG.
- [ ] Criar `wrangler.toml`, testar com `wrangler dev`, publicar.
- [x] Testar no celular e no modo escuro (prints em tela de 420 px).
- [ ] Revisar o perfil do GitHub (bio, pins, descrições).
- [x] Criar `servicos.json`, o script de status e a tarefa do GitHub Actions.
