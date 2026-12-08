import re

# Simulação de um AST simplificado (apenas linhas relevantes)
# O contrato vulnerável usa um preço interno sem verificação externa
VULNERABLE_CODE = """
contract PriceOracle {
    uint public internalPrice;

    function setPrice(uint newPrice) public {
        internalPrice = newPrice; // Vulnerabilidade: aceita qualquer valor sem verificação de oráculo externo
    }

    function getPrice() public view returns (uint) {
        return internalPrice;
    }
}
"""

# Regra de detecção estática: Procura por atribuição de preço a uma variável interna
# sem chamadas a funções de oráculo externas (simulado por 'chainlink_get_price' etc.)
def analyze_code_static(code: str) -> list:
    vulnerabilities = []
    lines = code.split('\n')
    
    for i, line in enumerate(lines):
        # Padrão simples: atribuição de preço sem verificação de oráculo externo
        if re.search(r'internalPrice\s*=\s*\w+', line) and not re.search(r'chainlink_get_price', line):
            vulnerabilities.append({
                "line": i + 1,
                "type": "Price Spoofing/Data Injection",
                "description": "Atribuição direta de preço a variável interna sem verificação de oráculo externo.",
                "code_snippet": line.strip()
            })
    return vulnerabilities

# Execução do PoC
results = analyze_code_static(VULNERABLE_CODE)

if results:
    print("--- Análise Estática Concluída ---")
    print(f"Vulnerabilidades detectadas: {len(results)}")
    for res in results:
        print(f"  [Linha {res['line']}] TIPO: {res['type']}")
        print(f"    Descrição: {res['description']}")
        print(f"    Código: {res['code_snippet']}")
else:
    print("--- Análise Estática Concluída ---")
    print("Nenhuma vulnerabilidade de manipulação de oráculo detectada pelo padrão atual.")

# Garantir que o experimento termina com código 0
import sys
sys.exit(0)