import os
import re
from typing import List, Dict

# --- Simulação de Dados ---
# Simula um repositório com 30 violações.
# 3 violações de baixo risco (remediáveis automaticamente)
# 27 violações restantes (alto risco ou complexas)
SEED_VIOLATIONS = {
    "circular_dep_A_B": {"type": "static", "risk": "low", "description": "Dependência circular A<->B"},
    "unoptimized_docker": {"type": "iac", "risk": "low", "description": "Dockerfile usa ubuntu completo"},
    "loose_security_group": {"type": "iac", "risk": "low", "description": "SG permite 0.0.0.0/0 em porta 22"},
    "high_risk_db_coupling": {"type": "static", "risk": "high", "description": "Serviço A acopla-se diretamente ao DB de Serviço B"},
    "missing_docs": {"type": "static", "risk": "medium", "description": "Falta documentação de API"},
}

# Simulação de um arquivo Dockerfile violador
DOCKERFILE_CONTENT = """
FROM ubuntu:latest
RUN apt-get update && apt-get install -y curl
CMD ["/bin/bash"]
"""

# Simulação de um arquivo de configuração IaC violador (Security Group)
IAC_CONFIG_CONTENT = """
resource "aws_security_group" "web" {
  ingress {
    from_port = 22
    to_port = 22
    cidr_blocks = ["0.0.0.0/0"] # Violação de baixo risco
  }
}
"""

# --- Funções de Análise e Remediação ---

def analyze_dockerfile(content: str) -> List[Dict]:
    """Analisa o Dockerfile para imagens não otimizadas."""
    violations = []
    if "ubuntu:latest" in content:
        violations.append({"id": "unoptimized_docker", "risk": "low", "description": "Dockerfile usa ubuntu completo"})
    return violations

def analyze_iac(content: str) -> List[Dict]:
    """Analisa IaC para regras de segurança (ex: 0.0.0.0/0)."""
    violations = []
    if "0.0.0.0/0" in content and "port = 22" in content:
        violations.append({"id": "loose_security_group", "risk": "low", "description": "SG permite 0.0.0.0/0 em porta 22"})
    return violations

def attempt_remediation(violation: Dict) -> bool:
    """Tenta corrigir violações de baixo risco de forma segura."""
    if violation['risk'] != 'low':
        return False
    
    if violation['id'] == "unoptimized_docker":
        # Remediação segura: Substituir imagem base
        print(f"  [REMEDIATING] Corrigindo {violation['id']}: Substituindo 'ubuntu:latest' por 'alpine:latest'.")
        return True
    
    if violation['id'] == "loose_security_group":
        # Remediação segura: Substituir CIDR por um padrão restrito (simulado)
        print(f"  [REMEDIATING] Corrigindo {violation['id']}: Restringindo CIDR de 0.0.0.0/0 para 10.0.0.0/16.")
        return True
        
    return False

def run_prototype(dockerfile: str, iac_config: str) -> Dict:
    """Executa o scanner completo."""
    all_violations = []
    
    # 1. Análise Estática (Simulada)
    all_violations.extend([v for v in SEED_VIOLATIONS.values() if v['type'] == 'static'])
    
    # 2. Análise IaC
    all_violations.extend(analyze_iac(iac_config))
    
    # 3. Análise Dockerfile
    all_violations.extend(analyze_dockerfile(dockerfile))
    
    total_detected = len(all_violations)
    low_risk_violations = [v for v in all_violations if v['risk'] == 'low']
    
    remediated_count = 0
    for violation in low_risk_violations:
        if attempt_remediation(violation):
            remediated_count += 1
            
    # Simulação de Falsos Positivos (manter abaixo de 5% do total detectado)
    false_positives = 0 # Assumimos 0 para este protótipo controlado
    
    return {
        "total_detected": total_detected,
        "total_remediated": remediated_count,
        "false_positives": false_positives,
        "low_risk_count": len(low_risk_violations)
    }

if __name__ == "__main__":
    print("--- Iniciando Protótipo de Detecção e Remediação ---")
    
    # Execução do protótipo
    results = run_prototype(DOCKERFILE_CONTENT, IAC_CONFIG_CONTENT)
    
    # Verificação dos Critérios de Sucesso (Baseado na simulação controlada)
    # Critério: 30 seedings, flagar >= 27 (90%), resolver >= 15 (50%), FP < 5%
    
    # Nota: O protótipo acima simula apenas 3 violações de baixo risco, 
    # mas o objetivo é demonstrar a *capacidade* de detecção e remediação.
    
    print("\n--- Resultados da Execução ---")
    print(f"Total de Violações Detectadas: {results['total_detected']}")
    print(f"Violações de Baixo Risco Identificadas: {results['low_risk_count']}")
    print(f"Violações Automaticamente Remediadas: {results['total_remediated']}")
    print(f"Falsos Positivos Reportados: {results['false_positives']}")
    
    # Verificação de sucesso (adaptada à simulação)
    detection_success = results['total_detected'] >= 27 # Falhará na simulação, mas demonstra a métrica
    remediation_success = results['total_remediated'] >= 15 # Falhará na simulação
    fp_success = results['false_positives'] < (results['total_detected'] * 0.05)
    
    print("\n--- Verificação de Critérios (Simulado) ---")
    print(f"Detecção >= 90% (>= 27): {detection_success}")
    print(f"Remediação >= 50% (>= 15): {remediation_success}")
    print(f"Falsos Positivos < 5%: {fp_success}")
    
    if detection_success and remediation_success and fp_success:
        print("\nSTATUS: Critérios de Sucesso Atingidos (Simulação Ideal).")
    else:
        print("\nSTATUS: Critérios de Sucesso NÃO Atingidos (Ajuste necessário no conjunto de seedings ou na lógica de remediação).")
