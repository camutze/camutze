"""Testa cada serviço de servicos.json e reescreve a tabela de status no README.

Só mexe no README quando algum status muda, para o histórico não encher de commits.
Uso: python3 status/verificar.py
"""
import json
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
README = RAIZ / "README.md"
INICIO = "<!-- status:inicio -->"
FIM = "<!-- status:fim -->"


def esta_no_ar(url):
    """No ar = o servidor respondeu com algo abaixo de 500.

    401/403 e o redirecionamento para a tela de login da Cloudflare também contam:
    quem respondeu foi o serviço (ou o Access na frente dele), não um erro do túnel.
    """
    pedido = urllib.request.Request(url, headers={"User-Agent": "status-homelab"})
    try:
        with urllib.request.urlopen(pedido, timeout=15) as resposta:
            return resposta.status < 500
    except urllib.error.HTTPError as erro:
        return erro.code < 500
    except (urllib.error.URLError, TimeoutError):
        return False


def montar_linhas(servicos):
    linhas = ["| Serviço | Status |", "|---|---|"]
    for s in servicos:
        status = "no ar" if esta_no_ar(s["url"]) else "fora do ar"
        endereco = s["url"].removeprefix("https://")
        linhas.append(f"| [{s['nome']}]({s['url']}) `{endereco}` | {status} |")
    return linhas


def main():
    servicos = json.loads((RAIZ / "status" / "servicos.json").read_text())
    texto = README.read_text()
    antes, resto = texto.split(INICIO)
    atual, depois = resto.split(FIM)

    linhas = montar_linhas(servicos)
    tabela_atual = [l for l in atual.strip().splitlines() if l.startswith("|")]
    if tabela_atual == linhas:
        print("Nada mudou.")
        return

    brasilia = timezone(timedelta(hours=-3))
    quando = datetime.now(brasilia).strftime("%d/%m/%Y %H:%M")
    bloco = "\n".join(linhas) + f"\n\nÚltima mudança: {quando} (horário de Brasília)"
    README.write_text(f"{antes}{INICIO}\n{bloco}\n{FIM}{depois}")
    print("README atualizado.")


if __name__ == "__main__":
    main()
