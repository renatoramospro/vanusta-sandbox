import re
import sys

# Simulação de um AST simplificado: Lista de tokens/eventos relevantes
# Em um framework real, isso viria de um parser (e.g., Solc/Slither)
VULNERABLE_CODE = """
contract PriceOracle {
    uint public internalPrice;

    function setPrice(uint newPrice) public {
        // Linha 6: Vulnerabilidade: atribuição direta
        internalPrice = newPrice; 
    }

    function getPrice() public view returns (uint) {
        return internalPrice;
    }
}
"""

# Lista de oráculos conhecidos que devem ser verificados
KNOWN_ORACLES = ["chainlink_get_price", "band_get_price"]

def analyze_code_semantic_simulation(code: str) -> list:
    """Simula análise semântica focando em atribuições de estado sem chamadas de oráculo."""
    vulnerabilities = []
    lines = code.split('\n')
    
    # Simulação de análise de fluxo de dados:
    # 1. Identificar atribuições a variáveis de preço (internalPrice = ...)
    # 2. Verificar se a linha contém uma chamada a um oráculo conhecido.
    
    for i, line in enumerate(lines):
        line_num = i + 1
        
        # Padrão de atribuição de preço
        if re.search(r'internalPrice\s*=\s*\w+', line):
            # Verifica se a linha contém alguma chamada de oráculo conhecida
            has_oracle_call = any(oracle in line for oracle in KNOWN_ORACLES)
            
            if not has_oracle_call:
                vulnerabilities.append({
                    "line": line_num,
                    "type": "Price Spoofing/Data Injection",
                    "description": "Atribuição direta de preço a variável interna sem verificação de oráculo externo conhecido.",
                    "code_snippet": line.strip()
                })
    return vulnerabilities

# Execução do PoC Corrigido
results = analyze_code_semantic_simulation(VULNERABLE_CODE)

if results:
    print("--- Análise Estática Semântica Simulação Concluída ---")
    print(f"Vulnerabilidades detectadas: {len(results)}")
    for res in results:
        print(f"  [Linha {res['line']}] TIPO: {res['type']}")
        print(f"    Descrição: {res['description']}")
        print(f"    Código: {res['code_snippet']}")
else:
    print("--- Análise Estática Semântica Simulação Concluída ---")
    print("Nenhuma vulnerabilidade de manipulação de oráculo detectada pelo padrão atual.")

# Garantir que o experimento termina com código 0
sys.exit(0)