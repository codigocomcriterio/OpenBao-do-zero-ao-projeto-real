# Policy da aplicação de faturamento
# Permite apenas ler o documento faturamento
path "secret/data/faturamento" {
  capabilities = ["read"]
}
