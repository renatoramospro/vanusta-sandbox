# Estrutura de pacotes simulada
# Domain.Product: Não deve ver Infrastructure.Persistence
# Domain.Order: Não deve ver Infrastructure.Persistence
# Infrastructure.Persistence: Deve ver Domain.Product e Domain.Order (via interfaces)

# Simulação de dependências (importações)
from domain.product import Product
from domain.order import Order
from infrastructure.persistence import ProductRepository # OK: Infra usa Domain

# Tentativa de violação (DEVE FALHAR)
try:
    from infrastructure.persistence import DatabaseConnection # Simula dependência de Infra -> Domain
    print("ERRO ARQUITETURAL: Dependência proibida detectada (Infra -> Domain).")
except ImportError:
    print("SUCESSO: Dependência proibida (Infra -> Domain) bloqueada pela estrutura de pacotes/visibilidade.")

# Tentativa de violação (DEVE FALHAR)
try:
    from domain.product import Product
    from infrastructure.persistence import DatabaseConnection # Simula dependência de Domain -> Infra
    print("ERRO ARQUITETURAL: Dependência proibida detectada (Domain -> Infra).")
except ImportError:
    print("SUCESSO: Dependência proibida (Domain -> Infra) bloqueada pela estrutura de pacotes/visibilidade.")

# Simulação de sucesso (Infra usa contratos de Domínio)
repo = ProductRepository()
print("SUCESSO: Infraestrutura utilizando contratos de Domínio.")