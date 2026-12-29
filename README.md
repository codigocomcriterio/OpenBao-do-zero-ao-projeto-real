# Aula 03 — O contêiner subiu. Por que o OpenBao está selado?

**Branch:** `aula-03` · **Arquivos da aula:** [`exemplo/`](exemplo/)

Este episódio sobe o OpenBao 2.7.4 com Docker Compose usando o armazenamento **Raft** ligado a um volume, inicializa o armazenamento uma única vez com três partes e limiar de duas e acompanha o desbloqueio até o servidor abrir. No fim, o status mostra `Initialized true`, `Sealed false` e `Storage Type raft`.

O laboratório ainda não grava nenhum segredo: isso fica para o próximo episódio. O acesso à API é HTTP local e os únicos valores usados são de laboratório.

## Arquivos exibidos no episódio

| Arquivo | O que mostra |
| --- | --- |
| [`exemplo/compose.yaml`](exemplo/compose.yaml) | O serviço `openbao`, a imagem `openbao:2.7.4`, a porta publicada só em `127.0.0.1:8200`, o arquivo de configuração montado como somente leitura e o volume `dados-openbao` ligado a `/openbao/file`. |
| [`exemplo/openbao.hcl`](exemplo/openbao.hcl) | A configuração do servidor: `ui`, `disable_mlock`, `api_addr`, `cluster_addr`, `listener "tcp"`, `tls_disable = true` e `storage "raft"`. |

Os dois arquivos são os mesmos do laboratório persistente do tutorial.

## Requisitos

- Docker com o plugin `docker compose`.
- Porta `8200` livre em `127.0.0.1`.
- Acesso para baixar a imagem `ghcr.io/openbao/openbao:2.7.4`.

Você não precisa instalar o comando `bao` no host: os comandos de terminal podem ser executados dentro do contêiner com `docker compose exec`.

No vídeo, os comandos aparecem sem o prefixo `docker compose exec` porque foram capturados em um contêiner de captura com o `bao` e o servidor no mesmo ambiente. Para acompanhar no seu computador, rode os comandos a partir de `exemplo` e acrescente `docker compose exec openbao` antes de cada comando `bao`, como nos exemplos abaixo. Os arquivos de configuração também podem ser copiados para outra pasta; nesse caso, rode o Docker Compose a partir dela.

## 1. Confira os arquivos antes de subir

Na pasta `exemplo`:

```bash
docker compose config
```

O comando confere o `compose.yaml` e mostra a configuração final sem iniciar o servidor. Compare as duas ligações de volume exibidas no `compose.yaml`:

- `./openbao.hcl:/openbao/config/openbao.hcl:ro`: o servidor lê a configuração, mas não pode alterá-la.
- `dados-openbao:/openbao/file`: a pasta que o Raft usa como `path` fica no volume `dados-openbao`, fora do contêiner.

O `name: openbao-persistente` ajuda o Docker a encontrar o mesmo projeto e o mesmo volume quando o contêiner for recriado. O comando do serviço é `bao server -config=/openbao/config/openbao.hcl`, sem a opção `-dev`.

## 2. Suba o servidor e leia o primeiro status

```bash
docker compose up -d
docker compose exec openbao bao status
```

Num volume novo, espere:

- `Initialized false`: o armazenamento ainda não foi preparado.
- `Sealed true`: os dados estão bloqueados.
- `Storage Type raft`: o armazenamento é o Raft configurado no `openbao.hcl`.

O `bao status` retorna código `2` enquanto o servidor está selado. Isso é esperado. Se o comando não conseguir conectar logo depois de subir, aguarde alguns segundos e tente de novo.

Se `Initialized` já aparecer como `true`, **pare**: esse volume já foi inicializado e você precisa das partes de desbloqueio daquela instalação. A inicialização acontece uma vez por armazenamento novo.

## 3. Inicialize o armazenamento uma única vez

```bash
docker compose exec openbao bao operator init -key-shares=3 -key-threshold=2
```

O comando prepara o armazenamento e mostra:

- **Três partes da chave de desbloqueio** (*Unseal Keys*). `-key-shares=3` cria três partes; `-key-threshold=2` exige duas partes diferentes para desbloquear.
- **Um token administrativo** (*Initial Root Token*). Ele autoriza operações depois que o servidor estiver aberto, mas não substitui uma parte da chave.

No seu terminal, os valores reais aparecem. Guarde-os em um gerenciador de senhas, fora do projeto e de qualquer gravação de tela. No vídeo, as partes e o token aparecem mascarados de propósito.

Confira o status depois da inicialização:

```bash
docker compose exec openbao bao status
```

Agora espere `Initialized true`, `Sealed true`, `Total Shares 3`, `Threshold 2` e `Unseal Progress 0/2`. O armazenamento foi preparado, mas o servidor continua bloqueado.

## 4. Desbloqueie com duas partes diferentes

Rode o comando abaixo e cole a primeira parte quando o terminal pedir:

```bash
docker compose exec openbao bao operator unseal
```

O prompt `Unseal Key (will be hidden)` não exibe o valor digitado ou colado. Depois da primeira parte, espere `Sealed true` e `Unseal Progress 1/2`.

Repita o comando com a segunda parte:

```bash
docker compose exec openbao bao operator unseal
```

Depois da segunda parte, espere `Sealed false`, `Storage Type raft`, além de `Cluster Name`, `Cluster ID`, `HA Mode active` e os índices do Raft. Por fim, confira o status:

```bash
docker compose exec openbao bao status
```

Os três sinais do estado final são `Initialized true`, `Sealed false` e `Storage Type raft`.

Não passe a parte da chave como argumento do comando (`bao operator unseal <parte>`): o prompt oculto evita que o valor fique no histórico do shell. Se precisar repetir o desbloqueio depois de um reinício, use duas partes diferentes da mesma instalação.

## 5. Encerre ou recomece

Para parar o laboratório preservando o volume:

```bash
docker compose down
```

O `down` remove o contêiner, mas o volume `dados-openbao` continua no disco. Por isso, não rode `bao operator init` de novo nesse volume: na próxima vez, ele já estará inicializado e selado.

Para refazer o laboratório do zero e obter outro volume novo:

```bash
docker compose down --volumes
```

O `--volumes` apaga o volume e os dados do laboratório. Use apenas quando quiser descartar esta instalação; para guardar os dados, um volume não substitui uma cópia de segurança.

O próximo episódio parte deste ambiente: grava o primeiro segredo no KV v2, recria o contêiner e confere que o valor continua no volume.

## Conferência realizada na captura

- [x] **O caminho dos dados:** `compose.yaml` liga `dados-openbao` a `/openbao/file`; `openbao.hcl` usa `storage "raft"` com `path = "/openbao/file"`.
- [x] **O primeiro status:** `Initialized false`, `Sealed true`, `Storage Type raft`; retorno `2`.
- [x] **Inicializar uma vez:** `bao operator init -key-shares=3 -key-threshold=2` retornou `0`, com três partes e um token; a saída gravada no registro troca os valores confidenciais por máscaras.
- [x] **Ainda selado:** `Initialized true`, `Sealed true`, `Total Shares 3`, `Threshold 2`, `Unseal Progress 0/2`; retorno `2`.
- [x] **Primeira parte:** `Unseal Progress 1/2` e `Sealed true`; a parte foi enviada pelo prompt oculto e não aparece no registro.
- [x] **Segunda parte:** `Sealed false`, `Storage Type raft`, `HA Mode active`; a segunda parte também ficou fora do registro.
- [x] **Os três sinais:** `Initialized true`, `Sealed false`, `Storage Type raft`; retorno `0`.

As capturas foram feitas no contêiner isolado `capturas-raft` (`docker compose --profile captura run --rm capturas-raft openbao-03-inicializacao`), sem rede e sem acesso ao Docker do host. O `captura.py` do episódio inicia um servidor com o mesmo HCL do material, trocando apenas o `path` do Raft para `/tmp/openbao-03-inicializacao/dados`. As partes e o token existiram apenas na memória do processo; ao final, o servidor foi parado, os dados temporários foram apagados e o `terminal.json` foi conferido para garantir que nenhum valor confidencial apareceu.

## Para continuar

- [Armazenamento Raft](https://openbao.org/docs/configuration/storage/raft/)
- [Comando operator init](https://openbao.org/docs/commands/operator/init/)
- [Comando operator unseal](https://openbao.org/docs/commands/operator/unseal/)
