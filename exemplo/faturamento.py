# Serviço de faturamento (exemplo simplificado)
import urllib.request

CHAVE_PAGAMENTOS = "chave-faturamento-v1"

def enviar_cobranca(valor):
    pedido = urllib.request.Request(
        "https://pagamentos.exemplo/cobranca",
        data=str(valor).encode(),
        headers={"Authorization": f"Bearer {CHAVE_PAGAMENTOS}"},
    )
    return urllib.request.urlopen(pedido).read()
