# Aula 04 — O segredo sobrevive a outro contêiner?

**Branch:** `aula-04` · **Arquivos da aula:** [`exemplo/`](exemplo/) · [Preparação na aula 03](https://github.com/codigocomcriterio/OpenBao-do-zero-ao-projeto-real/tree/aula-03)

## Requisitos

- Bash, Docker com o plugin Compose e porta local `127.0.0.1:8200` livre.
- Instalação inicializada na aula 03, duas partes distintas dessa instalação e seu `Initial Root Token`.
- O laboratório tem um nó e usa HTTP local.

Use a mesma pasta do laboratório da aula 03 ou a pasta [`exemplo/`](exemplo/) desta aula. Os arquivos `compose.yaml` e `openbao.hcl` são os mesmos do tutorial. O projeto padrão é `openbao-persistente`; num mesmo Docker, as duas cópias com esse nome usam o mesmo volume. Se você usou `docker compose -p outro-nome` na aula anterior, mantenha esse mesmo nome em todos os comandos. Se já havia dados e o status mostrar `Initialized false`, pare e confira o projeto e o volume.

Se você ainda não tiver feito a aula 03, siga o passo a passo da aula 03 para preparar e desbloquear a instalação. Se o serviço estiver parado, rode `docker compose up -d`, consulte `docker compose exec openbao bao status` e, se estiver selado, use duas partes distintas da mesma instalação para desbloqueá-lo.

## 1. Carregue o token sem mostrar o valor

No Bash, com o OpenBao desbloqueado:

```bash
read -r -s -p 'Initial Root Token: ' BAO_TOKEN
printf '\n'
export BAO_TOKEN
```

`read -s` oculta a entrada; `-r` preserva o texto digitado, e `-p` mostra o aviso. `printf` coloca o prompt seguinte em uma nova linha. O token fica na variável exportada no terminal atual. A opção `docker compose exec -e BAO_TOKEN` passa o valor ao comando dentro do contêiner. Se abrir outro terminal, repita a leitura do token. `lab-root` pertence ao modo de desenvolvimento da aula 02.

Se você usa `sudo` para rodar o Docker, comece os comandos autenticados com `sudo --preserve-env=BAO_TOKEN docker compose exec -e BAO_TOKEN ...`, conforme o tutorial.

## 2. Grave uma vez e leia a referência

Confira os motores já habilitados:

```bash
docker compose exec -e BAO_TOKEN openbao bao secrets list
```

Se `secret/` ainda não existir, habilite o KV v2:

```bash
docker compose exec -e BAO_TOKEN openbao \
  bao secrets enable -path=secret kv-v2
```

Grave uma vez. Se `faturamento` já existir, pule o `put` e preserve o valor e a versão atuais.

```bash
docker compose exec -e BAO_TOKEN openbao \
  bao kv put -mount=secret faturamento api_key=chave-persistente-v1
docker compose exec -e BAO_TOKEN openbao \
  bao kv get -mount=secret faturamento
```

A saída completa do `get` mostra tanto a versão quanto `api_key`. Num laboratório novo, anote `version 1` e `chave-persistente-v1`. Para consultar só o valor, como no tutorial, acrescente `-field=api_key` após `-mount=secret`.

## 3. Recrie o contêiner usando o mesmo volume

```bash
docker compose ps -q openbao
docker compose down
docker compose up -d
docker compose ps -q openbao
docker compose exec openbao bao status
```

Os identificadores de `ps -q` devem ser diferentes. `down` remove o contêiner e mantém o volume. O novo processo deve mostrar `Initialized true` e `Sealed true`; o retorno `2` é esperado quando está selado. Se o servidor ainda estiver começando e não responder, confira `docker compose logs --tail 30 openbao` e tente de novo. Não rode `init` de novo.

Desbloqueie com duas partes diferentes da instalação original, usando o prompt oculto de cada comando:

```bash
docker compose exec openbao bao operator unseal
docker compose exec openbao bao operator unseal
docker compose exec -e BAO_TOKEN openbao \
  bao kv get -mount=secret faturamento
```

Confirme `Unseal Progress 1/2` após a primeira parte e `Sealed false` após a segunda. A última leitura deve devolver a mesma chave e a mesma versão. A prova é a leitura após a troca do contêiner, sem outro `put`.

## 4. Encerre preservando o volume

```bash
unset BAO_TOKEN
docker compose down
```

`unset` tira a variável do terminal; a credencial segue válida no servidor. `down --volumes` apagaria os dados deste laboratório. O volume permite recriar o contêiner, mas não substitui um backup.

## O que foi validado na gravação

O teste reproduziu a preparação da aula 03 em um projeto Compose descartável, com volume separado e sem publicar a porta no host. Houve exatamente um `put`. O identificador do contêiner mudou, a montagem `/openbao/file` manteve o mesmo volume, e as duas leituras devolveram `chave-persistente-v1` na versão `1`. Após o último `down` exibido, o volume ainda existia. O token e as partes de desbloqueio não entraram na gravação.
