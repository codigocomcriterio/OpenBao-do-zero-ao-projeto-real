# Aula 01 — Para que serve o OpenBao?

**Branch:** `aula-01` · **Arquivos da aula:** [`exemplo/`](exemplo/)

Este episódio apresenta os conceitos que aparecem nos primeiros laboratórios da playlist e mostra um OpenBao real em modo de desenvolvimento. Você não precisa executar nada para acompanhar: as capturas do vídeo foram geradas em contêineres e o material abaixo reproduz os mesmos arquivos exibidos na tela.

## Arquivos de exemplo exibidos no episódio

| Arquivo | O que mostra |
| --- | --- |
| [`exemplo/faturamento.py`](exemplo/faturamento.py) | O problema: a chave de pagamentos escrita no código. |
| [`exemplo/faturamento_openbao.py`](exemplo/faturamento_openbao.py) | A alternativa: o programa lê endereço e token das variáveis de ambiente e busca `api_key` no OpenBao. |
| [`exemplo/faturamento-leitura.hcl`](exemplo/faturamento-leitura.hcl) | A policy que permite apenas `read` em `secret/data/faturamento`. |

Os valores desses arquivos são fictícios. No laboratório do vídeo, o token de aplicação é criado com apenas a leitura de `faturamento`; por isso a leitura de `suporte` é negada e, depois de revogado, o token deixa de acessar o OpenBao.

## Um problema, uma alternativa

Imagine uma ferramenta de faturamento que envia cobranças. Ela precisa de uma chave do serviço de pagamentos. Quando essa chave fica no código, quem tem uma cópia do projeto também consegue lê-la. Quando a chave muda, todas as cópias precisam ser atualizadas.

O OpenBao guarda o segredo em um lugar separado e controla quem pode consultá-lo. O programa continua sabendo **onde pedir**, mas não carrega o valor dentro do código.

## Duas perguntas diferentes

| Pergunta | Conceito | Exemplo |
| --- | --- | --- |
| Quem está pedindo? | Autenticação | Neste laboratório, um token de aplicação já criado identifica quem faz o pedido. |
| O que essa identidade pode fazer? | Autorização | Uma policy permite ler `faturamento`, mas nega `suporte`. |

No laboratório, o programa apresenta o **token** já criado nos pedidos ao OpenBao. Entrar na interface com esse token não garante acesso a todos os documentos: a policy ainda pode negar a operação.

## O que é um segredo no KV v2?

O KV v2 guarda documentos com campos e valores e mantém um histórico de versões. Os exemplos do episódio são fictícios.

| Parte | Exemplo | Função |
| --- | --- | --- |
| Ponto de montagem (*mount*) | `secret` | Onde o KV v2 está habilitado. |
| Documento | `faturamento` | Nome do segredo consultado. |
| Campo | `api_key` | Nome de um dado dentro do documento. |
| Valor | `chave-faturamento-v1` | Conteúdo inventado usado no exemplo. |

Ao gravar outro conteúdo no mesmo documento, o KV v2 cria uma nova versão do documento inteiro. A leitura normal retorna a versão mais recente. Versões anteriores ainda disponíveis podem ser consultadas pelo número.

## O mesmo documento, caminhos diferentes

| Onde você está | Como chega ao documento |
| --- | --- |
| Navegador | Abre `secret` e seleciona `faturamento`. |
| Terminal | `bao kv get -mount=secret faturamento` |
| API HTTP | `GET /v1/secret/data/faturamento` |
| Policy | `secret/data/faturamento` |

Na API, `/v1/` é o prefixo da API do OpenBao, não a versão do KV. `data/` indica o conteúdo do documento no KV v2. A policy usa o caminho sem `/v1/`.

Um exemplo de regra que permite apenas leitura de `faturamento`:

```hcl
path "secret/data/faturamento" {
  capabilities = ["read"]
}
```

Essa regra permite ler **todos os campos** do documento `faturamento`. Por isso, dados de equipes diferentes devem ficar em documentos diferentes.

## Token e chave de pagamentos não são a mesma coisa

- **Token do OpenBao:** usado pelo programa para pedir o segredo ao OpenBao.
- **Chave de pagamentos:** usada pelo programa para enviar uma cobrança ao serviço de pagamentos.

Revogar o token interrompe novos pedidos ao OpenBao. Se o programa já copiou a chave de pagamentos, ela continua existindo. Para invalidá-la, a ação precisa ser feita no serviço de pagamentos.

## Estático e dinâmico

Um **segredo estático** é gravado e consultado, como os documentos em KV v2. Um **segredo dinâmico** é criado sob demanda com prazo de validade; por exemplo, o OpenBao pode pedir ao PostgreSQL um usuário temporário. O prazo do token e o prazo dessa credencial são controlados separadamente.

## Para continuar

- [Conceitos do OpenBao](https://openbao.org/docs/concepts/)
- [KV v2](https://openbao.org/docs/secrets/kv/kv-v2/)
- No próximo episódio da playlist, vamos subir o OpenBao com Docker Compose e gravar uma chave de teste.
