# Simulação de um ambiente onde o Ring 3 pode ser manipulado
class Ring3API:
    def get_process_list(self):
        # Simula uma API do Windows que pode ser hookeada
        print("[Ring 3 API] Executando EnumProcesses...")
        # O cheat intercepta e remove o processo 'Game.exe'
        return ["System.exe", "Browser.exe"]

# Simulação de acesso direto ao kernel (Ring 0)
class Ring0KernelAccess:
    def get_process_list(self):
        # Simula acesso direto à estrutura EPROCESS do kernel
        print("[Ring 0 Kernel] Acessando estrutura EPROCESS nativa...")
        # O kernel não é enganado pelo hook do Ring 3
        return ["System.exe", "Browser.exe", "Game.exe"]

# Cenário de teste: Detecção de injeção (Game.exe está presente no kernel, mas não na API)
api = Ring3API()
kernel = Ring0KernelAccess()

api_list = api.get_process_list()
kernel_list = kernel.get_process_list()

print(f"\nLista via Ring 3 (Vulnerável): {api_list}")
print(f"Lista via Ring 0 (Confiável): {kernel_list}")

# Teste de detecção: Se o processo esperado não está na API, mas está no Kernel, há manipulação.
expected_process = "Game.exe"
is_manipulated = expected_process in kernel_list and expected_process not in api_list

print(f"\n--- Resultado da Simulação ---")
print(f"Processo '{expected_process}' detectado no Kernel: {expected_process in kernel_list}")
print(f"Processo '{expected_process}' detectado na API: {expected_process in api_list}")
print(f"Manipulação detectada (Kernel OK, API Falha): {is_manipulated}")

# O experimento deve terminar com código 0 e mostrar o resultado observável
assert is_manipulated == True