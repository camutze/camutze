"""Testa cada serviço de servicos.json e salva o resultado em dois lugares:

- README.md: a tabela do perfil do GitHub;
- public/status.json: lido pelo site para mostrar a tag "online" em cada botão.

Só mexe nos arquivos quando algum status muda, para o histórico não encher de commits
(e o site não ser republicado à toa).
Uso: python3 status/verificar.py
"""
import json
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
README = RAIZ / "README.md"
STATUS_JSON = RAIZ / "public" / "status.json"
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


def status_anterior():
    try:
        return json.loads(STATUS_JSON.read_text())["servicos"]
    except (FileNotFoundError, KeyError, json.JSONDecodeError):
        return None


def salvar_readme(servicos, status, quando):
    linhas = ["| Serviço | Status |", "|---|---|"]
    for s in servicos:
        texto = "no ar" if status[s["url"]] else "fora do ar"
        endereco = s["url"].removeprefix("https://")
        linhas.append(f"| [{s['nome']}]({s['url']}) `{endereco}` | {texto} |")

    antes, resto = README.read_text().split(INICIO)
    _, depois = resto.split(FIM)
    bloco = "\n".join(linhas) + f"\n\nÚltima mudança: {quando} (horário de Brasília)"
    README.write_text(f"{antes}{INICIO}\n{bloco}\n{FIM}{depois}")


def salvar_json(status, quando):
    dados = {"atualizado": quando, "servicos": status}
    STATUS_JSON.write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n")


def main():
    servicos = json.loads((RAIZ / "status" / "servicos.json").read_text())
    status = {s["url"]: esta_no_ar(s["url"]) for s in servicos}

    if status == status_anterior():
        print("Nada mudou.")
        return

    brasilia = timezone(timedelta(hours=-3))
    quando = datetime.now(brasilia).strftime("%d/%m/%Y %H:%M")
    salvar_readme(servicos, status, quando)
    salvar_json(status, quando)
    print("Status atualizado.")


if __name__ == "__main__":
    main()
