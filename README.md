# OpenBao na prática — arquivos das aulas

Arquivos de exemplo usados nos episódios já produzidos da playlist **OpenBao na prática**, do canal **Código com Critério**.

Cada aula fica em uma branch isolada, com o próprio README e apenas os arquivos daquele episódio:

| Aula | Branch | Episódio | Arquivos |
| --- | --- | --- | --- |
| 01 | `aula-01` | Para que serve o OpenBao? | `faturamento.py`, `faturamento_openbao.py`, `faturamento-leitura.hcl` |
| 02 | `aula-02` | O que acontece com o segredo ao reiniciar? | `compose.yaml`, `resposta.json` |
| 03 | `aula-03` | O contêiner subiu. Por que o OpenBao está selado? | `compose.yaml`, `openbao.hcl` |
| 04 | [`aula-04`](https://github.com/codigocomcriterio/OpenBao-do-zero-ao-projeto-real/tree/aula-04) | O segredo sobrevive a outro contêiner? | `compose.yaml`, `openbao.hcl` |

As próximas branches serão criadas conforme os episódios seguintes forem produzidos.

## Como usar

Baixe apenas a branch da aula que quiser acompanhar:

```bash
git clone --branch aula-03 --single-branch <url-do-repositorio> openbao-aula-03
```

Ou, se já tiver o repositório clonado:

```bash
git switch aula-03
```

Cada branch é independente (tem histórico próprio), então não faça merge entre elas. Os arquivos de exemplo ficam na pasta `exemplo/` da branch, e o `README.md` da branch explica os requisitos e o passo a passo do episódio.

## Aviso

Os valores dos exemplos são fictícios e os laboratórios são locais e descartáveis. O repositório não inclui `keys.txt`, `.privado/`, `.env`, `.venv/` nem snapshots. Para dados reais, use um ambiente seguro e siga a documentação do OpenBao.
