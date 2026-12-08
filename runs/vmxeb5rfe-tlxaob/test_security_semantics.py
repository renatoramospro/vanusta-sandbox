import re

# Cenário 1: Porta aberta, mas restrita por Security Group (Seguro)
tf_safe = """
resource "aws_security_group" "safe_sg" {
  name        = "safe-sg"
  description = "Allows internal traffic only"
  ingress {
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["10.0.0.0/16"] # Restrito à VPC
  }
}
"""

# Cenário 2: Porta aberta para o mundo (Inseguro)
tf_unsafe = """
resource "aws_security_group" "unsafe_sg" {
  name        = "unsafe-sg"
  description = "Exposes service to the world"
  ingress {
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"] # Aberto globalmente
  }
}
"""

def simple_string_scan(code):
    """Simula uma análise ingênua baseada apenas em regex."""
    # Busca por qualquer menção de porta 80
    if re.search(r"from_port\s*=\s*80", code):
        return "Potencial vulnerabilidade (Porta 80 encontrada)"
    return "OK"

# Execução e observação
result_safe = simple_string_scan(tf_safe)
result_unsafe = simple_string_scan(tf_unsafe)

print(f"Cenário Seguro (Restrito): {result_safe}")
print(f"Cenário Inseguro (Global): {result_unsafe}")

# Demonstração do erro conceitual: Ambos são sinalizados, mas apenas o segundo é crítico.
if result_safe == result_unsafe:
    print("\n[ALERTA] A análise superficial falha em distinguir contexto de segurança.")
else:
    print("\n[SUCESSO] A análise superficial não é suficiente para segurança IaC.")