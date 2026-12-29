# A chave de pagamentos não fica mais neste arquivo
import json
import os
import urllib.request

OPENBAO = os.environ["OPENBAO_ADDR"]
TOKEN = os.environ["OPENBAO_TOKEN"]

def ler_chave():
    pedido = urllib.request.Request(
        f"{OPENBAO}/v1/secret/data/faturamento",
        headers={"X-Vault-Token": TOKEN},
    )
    with urllib.request.urlopen(pedido) as resposta:
        return json.load(resposta)["data"]["data"]["api_key"]
