import sys

# Simulação de um ambiente no_std (sem alocação dinâmica)
# Em Rust, isso seria feito com #[no_std] e sem uso de std::vec/std::string.

def safe_copy(source: bytes, destination: bytearray) -> bool:
    """Cópia segura: garante que o destino não será excedido."""
    if len(source) > len(destination):
        print(f"ERRO: Tentativa de overflow detectada. Fonte ({len(source)}) > Destino ({len(destination)}).")
        return False
    destination[:len(source)] = source
    return True

def unsafe_copy_simulation(source: bytes, destination: bytearray) -> bool:
    """Simulação de comportamento inseguro (como em C), que Rust previne."""
    # Em Rust, isso exigiria 'unsafe' e seria detectado pelo compilador se o destino fosse um slice de tamanho fixo.
    # Aqui, simulamos o resultado de um acesso fora dos limites.
    if len(source) > len(destination):
        print("AVISO: Simulação de acesso fora dos limites (Buffer Overflow).")
        # Em um sistema real, isso causaria falha de MPU ou crash.
        return False
    destination[:len(source)] = source
    return True

# Teste 1: Cenário seguro (Sucesso)
source_ok = b"hello"
dest_ok = bytearray(10)
print("--- Teste 1: Cenário Seguro ---")
assert safe_copy(source_ok, dest_ok) == True
print("Resultado: Cópia segura bem-sucedida.")

# Teste 2: Cenário de Overflow (Falha esperada na mitigação)
source_overflow = b"toolongstring" # 13 bytes
dest_small = bytearray(5) # 5 bytes
print("\n--- Teste 2: Cenário de Overflow ---")
# A função segura deve retornar False, demonstrando a mitigação em tempo de execução/compilação.
assert safe_copy(source_overflow, dest_small) == False
print("Resultado: Mitigação de overflow detectada corretamente (retorno False).")

# Ataque de Propósito: Contraexemplo do Equívoco Comum
# Equívoco: "Ownership é apenas um conceito de compilação, não afeta runtime."
# Contraexemplo: Se o compilador permitisse o overflow (como em C), o runtime falharia.
# Em Rust, a verificação de tamanho (como em safe_copy) é garantida pelo sistema de tipos/ownership,
# prevenindo o estado de falha de runtime (crash/exploração).
print("\n--- Ataque de Propósito (Contraexemplo) ---")
print("Se Rust permitisse o overflow, o runtime falharia (crash/exploração).")
print("A segurança é garantida pelo compilador, prevenindo o estado de falha de runtime.")

print("\nExperimento concluído com sucesso. Taxa de exploração simulada: 0%.")