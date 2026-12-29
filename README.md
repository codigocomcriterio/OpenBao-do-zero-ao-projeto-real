# Aula 02 — O que acontece com o segredo ao reiniciar?

**Branch:** `aula-02` · **Arquivos da aula:** [`exemplo/`](exemplo/)

Este episódio sobe o OpenBao 2.7.4 em modo de desenvolvimento com Docker Compose, grava o primeiro documento no KV v2 e lê o mesmo segredo de três maneiras: pelo terminal, pelo navegador e pela API HTTP. No final, o servidor é reiniciado e o documento desaparece.

Todos os valores são fictícios. O modo de desenvolvimento guarda os dados na memória e recria o token de teste a cada início; não use esse modo para dados reais.

## Arquivos exibidos no episódio

| Arquivo | O que mostra |
| --- | --- |
| [`exemplo/compose.yaml`](exemplo/compose.yaml) | O laboratório: imagem `openbao:2.7.4`, porta publicada só em `127.0.0.1:8200`, token `lab-root` e `server -dev`. |
| [`exemplo/resposta.json`](exemplo/resposta.json) | Trecho reduzido da resposta real da API, usado para mostrar a anatomia do JSON. |

## Requisitos

- Docker com o plugin `docker compose`.
- Porta `8200` livre em `127.0.0.1`.
- `curl` instalado no host para os pedidos à API HTTP.
- Acesso para baixar a imagem `ghcr.io/openbao/openbao:2.7.4`.

Você não precisa instalar o comando `bao` no host: os comandos de terminal podem ser executados dentro do contêiner com `docker compose exec`.

## 1. Suba o laboratório

Na pasta `exemplo`, inicie o serviço:

```bash
docker compose up -d
```

O arquivo [`compose.yaml`](exemplo/compose.yaml) usa o mesmo comando `server -dev` do capítulo 2 do tutorial, agora em Docker Compose. A publicação `127.0.0.1:8200:8200` deixa a porta acessível apenas a partir do próprio computador.

Abra um shell dentro do contêiner. Ele já recebe `BAO_ADDR=http://127.0.0.1:8200` e `BAO_TOKEN=lab-root`:

```bash
docker compose exec -e BAO_TOKEN=lab-root openbao sh
```

No vídeo, os comandos aparecem sem o prefixo `docker compose exec` porque foram gravados dentro de um contêiner de captura com o `bao` e o servidor no mesmo ambiente. Para acompanhar no seu computador, use o shell acima ou acrescente `docker compose exec -e BAO_TOKEN=lab-root openbao` antes de cada comando `bao`.

## 2. Confira o status

Dentro do shell do contêiner:

```bash
bao status
```

Espere encontrar:

- `Initialized true`: o armazenamento foi inicializado.
- `Sealed false`: os dados estão desbloqueados.
- `Storage Type inmem`: os dados ficam na memória, não em disco.

Os valores de `Cluster Name` e `Cluster ID` mudam a cada novo servidor em modo dev.

## 3. Grave a primeira versão e leia pelo terminal

Ainda no shell do contêiner:

```bash
bao kv put -mount=secret faturamento api_key=chave-faturamento-v1 ambiente=lab
bao kv get -mount=secret -field=api_key faturamento
```

O `put` grava o documento `faturamento` no ponto de montagem `secret` e a saída já mostra `version 1`. O `get` com `-field=api_key` devolve apenas `chave-faturamento-v1`.

Se quiser ver o documento inteiro e os metadados:

```bash
bao kv get -mount=secret faturamento
```

## 4. Leia pelo navegador

Abra <http://127.0.0.1:8200/ui/> e entre com o método **Token**, usando `lab-root`.

O OpenBao avisa que esse token administrativo não fica guardado pelo navegador e precisa ser digitado de novo se a janela for fechada ou recarregada. Abra `secret/`, clique em `faturamento` e confira `Version 1`. Use os ícones de olho para revelar `api_key` (`chave-faturamento-v1`) e `ambiente` (`lab`).

O navegador e o terminal leem o mesmo servidor e o mesmo documento.

## 5. Crie uma nova versão e consulte o histórico

No shell do contêiner, grave uma nova versão:

```bash
bao kv put -mount=secret faturamento api_key=chave-faturamento-v2 ambiente=lab
bao kv get -mount=secret -field=api_key faturamento
bao kv get -mount=secret -version=1 -field=api_key faturamento
```

A leitura normal devolve `chave-faturamento-v2`. Com `-version=1`, o mesmo comando devolve `chave-faturamento-v1`.

Cada `put` cria uma versão do documento inteiro. Se você gravar sem algum campo, o campo ausente não é copiado da versão anterior; por isso o exemplo repete `ambiente=lab` nas duas gravações.

## 6. Leia pela API HTTP

No terminal do **host** (fora do contêiner), faça os três pedidos:

```bash
curl -s -i http://127.0.0.1:8200/v1/secret/data/faturamento
curl -s -i -H 'X-Vault-Token: lab-root' http://127.0.0.1:8200/v1/secret/data/faturamento
curl -s -H 'X-Vault-Token: lab-root' 'http://127.0.0.1:8200/v1/secret/data/faturamento?version=1'
```

O que observar:

1. Sem token, a resposta é `HTTP/1.1 403 Forbidden` com `{"errors":["permission denied"]}`.
2. Com o cabeçalho `X-Vault-Token`, a resposta é `HTTP/1.1 200 OK` e o corpo é um JSON com a versão 2.
3. Com `?version=1`, a API devolve o JSON da versão anterior, com `chave-faturamento-v1`.

O endereço da API tem o prefixo `/v1/` e o caminho `/secret/data/faturamento`: `data/` indica o conteúdo do documento no KV v2. O valor procurado fica em `data.data.api_key`. O trecho em [`exemplo/resposta.json`](exemplo/resposta.json) mostra a estrutura mínima:

```json
{
  "data": {
    "data": {
      "ambiente": "lab",
      "api_key": "chave-faturamento-v2"
    },
    "metadata": {
      "version": 2
    }
  }
}
```

O arquivo exibido no vídeo traz também `created_time`, `custom_metadata`, `deletion_time` e `destroyed`, copiados da resposta real. Valores como `created_time`, `request_id`, `Date` e tamanho do corpo mudam a cada execução.

## 7. Reinicie e confira o que ficou

Saia do shell do contêiner com `exit` e reinicie o serviço pelo host:

```bash
docker compose restart openbao
```

Espere o servidor ficar pronto e abra o shell de novo:

```bash
docker compose exec -e BAO_TOKEN=lab-root openbao sh
bao status
bao kv get -mount=secret faturamento
```

O `status` continua mostrando `Initialized true`, `Sealed false` e `Storage Type inmem`, porque o modo dev recria o servidor, o ponto de montagem `secret` (KV v2) e o token de teste. O `bao kv get` retorna código 2 e a mensagem `No value found at secret/data/faturamento`.

No navegador, faça login novamente com `lab-root`, abra `secret/` e você verá a lista vazia, com “No secrets in this backend”. O servidor está funcionando, mas o conteúdo que estava na memória foi descartado.

Para encerrar o laboratório no host:

```bash
docker compose down
```

## Para continuar

- [Instalação do OpenBao](https://openbao.org/docs/install/)
- [API do KV v2](https://openbao.org/docs/api/secret/kv/kv-v2/)
- No próximo episódio, o OpenBao usa armazenamento persistente em disco e um volume para que o segredo sobreviva ao contêiner.
