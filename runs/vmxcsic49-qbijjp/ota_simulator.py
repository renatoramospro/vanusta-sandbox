import random

# Constantes de segurança e estado
CURRENT_VERSION = 10
SECURE_KEY_PUBLIC = "FABRICANT_PUBLIC_KEY"
MAX_ACCEPTABLE_VERIFICATION_FAIL = 0.001
MAX_ACCEPTABLE_WRITE_FAIL = 0.005
MAX_ACCEPTABLE_BOOT_FAIL = 0.001

def verify_signature(firmware_data, signature, public_key):
    """Simula verificação criptográfica. Assume sucesso se a assinatura for 'valid'."""
    return signature == "valid"

def check_rollback(new_version, current_version):
    """Implementa a regra de rollback seguro: rejeitar downgrade."""
    return new_version >= current_version

def simulate_ota_update(new_version, signature, energy_failure_rate=0.01, write_failure_rate=0.003, boot_failure_rate=0.0005):
    """Simula o fluxo completo de OTA, incluindo falhas aleatórias."""
    
    # 1. Verificação de Autenticidade/Integridade
    if not verify_signature(f"fw_{new_version}", signature, SECURE_KEY_PUBLIC):
        return False, "Falha de Assinatura"

    # 2. Verificação de Rollback Seguro
    if not check_rollback(new_version, CURRENT_VERSION):
        return False, "Tentativa de Downgrade Ilegal"

    # 3. Simulação de Falhas de Implementação
    if random.random() < energy_failure_rate:
        return False, "Falha de Energia Durante Gravação"
    
    if random.random() < write_failure_rate:
        return False, "Falha de Gravação (Corrupção)"

    # 4. Simulação de Boot Pós-Update (Health Check)
    if random.random() < boot_failure_rate:
        # Simula falha no novo bank, forçando rollback automático
        return False, "Falha de Boot (Rollback Automático)"
    
    # Sucesso
    return True, "Atualização Concluída com Sucesso"

# --- Teste de Stress Simulado ---
NUM_TESTS = 10000
success_count = 0
failure_counts = {"Verification": 0, "Rollback": 0, "Energy": 0, "Write": 0, "Boot": 0}

print(f"--- Iniciando Simulação de {NUM_TESTS} Atualizações OTA ---")

for _ in range(NUM_TESTS):
    # Simula um pacote válido (assinatura 'valid')
    new_version = CURRENT_VERSION + 1 + random.randint(0, 10)
    signature = "valid"
    
    success, reason = simulate_ota_update(new_version, signature)
    
    if success:
        success_count += 1
    else:
        # Classifica a falha simulada (simplificado para o teste)
        if "Assinatura" in reason:
            failure_counts["Verification"] += 1
        elif "Downgrade" in reason:
            failure_counts["Rollback"] += 1
        elif "Energia" in reason:
            failure_counts["Energy"] += 1
        elif "Gravação" in reason:
            failure_counts["Write"] += 1
        elif "Boot" in reason:
            failure_counts["Boot"] += 1

# --- Avaliação de Métricas ---
total_failures = NUM_TESTS - success_count
overall_failure_rate = total_failures / NUM_TESTS

print("\n--- Resultados da Simulação ---")
print(f"Total de Testes: {NUM_TESTS}")
print(f"Sucessos: {success_count}")
print(f"Falhas Totais: {total_failures}")
print(f"Taxa de Falha Geral: {overall_failure_rate:.4f}")

print("\n--- Detalhamento de Falhas ---")
for key, count in failure_counts.items():
    rate = count / NUM_TESTS
    print(f"{key}: {count} ocorrências ({rate:.4f})")

# Verificação do Critério de Sucesso (Taxa de Falha Geral < 1%)
if overall_failure_rate < 0.01:
    print("\n✅ CRITÉRIO DE SUCESSO ATINGIDO: Taxa de falha geral < 1%.")
else:
    print("\n❌ CRITÉRIO DE SUCESSO FALHADO: Taxa de falha geral >= 1%.")

# Verificação de métricas específicas (para rigor)
if failure_counts["Verification"] / NUM_TESTS < MAX_ACCEPTABLE_VERIFICATION_FAIL:
    print("✅ Métrica de Verificação (< 0.1%) OK.")
else:
    print("❌ Métrica de Verificação FALHOU.")

if failure_counts["Write"] / NUM_TESTS < MAX_ACCEPTABLE_WRITE_FAIL:
    print("✅ Métrica de Gravação (< 0.5%) OK.")
else:
    print("❌ Métrica de Gravação FALHOU.")

if failure_counts["Boot"] / NUM_TESTS < MAX_ACCEPTABLE_BOOT_FAIL:
    print("✅ Métrica de Boot (< 0.1%) OK.")
else:
    print("❌ Métrica de Boot FALHOU.")