import time
import random

# --- Simulação do Serviço Externo ---
# Este serviço falha 2 vezes e só retorna sucesso na 3ª tentativa (simulando instabilidade transitória)
ATTEMPT_COUNT = 0
MAX_FAILURES = 2

def external_service_call(attempt: int) -> dict:
    """Simula uma chamada de API externa instável."""
    global ATTEMPT_COUNT
    ATTEMPT_COUNT = attempt
    print(f"--- Chamada Externa: Tentativa {attempt} ---")
    
    if attempt <= MAX_FAILURES:
        # Simula erro 500
        print("ERRO SIMULADO: Serviço indisponível (500).")
        raise ConnectionError("Service Unavailable")
    else:
        # Sucesso
        print("SUCESSO SIMULADO: Dados recebidos (200).")
        return {"status": "completed", "data": "payload_ok"}

# --- Orquestrador do Fluxo de Trabalho ---
MAX_RETRIES = 3
TIMEOUT_SECONDS = 5

def run_workflow():
    """Orquestra o fluxo de trabalho com lógica de retry."""
    print("\n[ORQUESTRADOR] Iniciando fluxo de trabalho...")
    
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            # Simula o tempo de latência
            time.sleep(0.1) 
            
            # Tenta a chamada externa
            result = external_service_call(attempt)
            
            # Se chegou aqui, o serviço respondeu com sucesso
            print("[ORQUESTRADOR] Fluxo concluído com sucesso na tentativa:", attempt)
            return True, result
            
        except ConnectionError as e:
            print(f"[ORQUESTRADOR] Falha na tentativa {attempt}: {e}")
            if attempt < MAX_RETRIES:
                print("[ORQUESTRADOR] Aguardando antes de retentar...")
                time.sleep(1) # Espera antes do próximo retry
            else:
                print("[ORQUESTRADOR] Limite de retries atingido. Falha de orquestração.")
                return False, {"error": "Max retries exceeded"}
        except Exception as e:
            print(f"[ORQUESTRADOR] Erro inesperado: {e}")
            return False, {"error": "Unexpected error"}

# --- Execução e Validação ---
if __name__ == "__main__":
    # Resetar contador para garantir reprodutibilidade do teste
    ATTEMPT_COUNT = 0
    
    success, output = run_workflow()
    
    if success:
        print("\n[VALIDAÇÃO] O fluxo orquestrado foi bem-sucedido.")
        print(f"Resultado final: {output}")
        # O experimento deve terminar com código 0
        exit(0) 
    else:
        print("\n[VALIDAÇÃO] O fluxo orquestrado FALHOU após todos os retries.")
        # Para fins de teste, se falhar, deve ser detectado como falha de orquestração
        exit(1)