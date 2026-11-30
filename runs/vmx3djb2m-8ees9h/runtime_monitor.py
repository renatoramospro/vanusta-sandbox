import time
import random

# Simulação de um motor de políticas (Policy Engine)
def check_policy(event_type: str, payload: dict) -> bool:
    """Retorna True se a política for violada."""
    # Política de exemplo: Proibir acesso a /admin por usuários não autenticados
    if event_type == "HTTP_REQUEST" and payload.get("path") == "/admin" and payload.get("auth_level") == "unauthenticated":
        return True
    return False

# Simulação do fluxo de runtime
def simulate_runtime_event():
    start_time = time.time()
    
    # 1. Ocorrência da violação
    violation_event = {
        "type": "HTTP_REQUEST",
        "path": "/admin",
        "auth_level": "unauthenticated",
        "timestamp_occurrence": start_time
    }
    
    # 2. Coleta e Processamento (Simulação de latência de 1-3s)
    processing_delay = random.uniform(1.0, 3.0)
    time.sleep(processing_delay)
    
    # 3. Avaliação da Política
    is_violation = check_policy(violation_event["type"], violation_event)
    
    # 4. Geração de Alerta
    alert_time = time.time()
    detection_latency = alert_time - violation_event["timestamp_occurrence"]
    
    if is_violation:
        print(f"--- VIOLAÇÃO DETECTADA ---")
        print(f"Ocorrência: {violation_event['timestamp_occurrence']:.2f}")
        print(f"Alerta Gerado: {alert_time:.2f}")
        print(f"Latência de Detecção: {detection_latency:.2f} segundos")
        
        # Verificação do Critério de Sucesso (<= 5s)
        assert detection_latency <= 5.0, "Falha no SLA de 5 segundos."
        print("Critério de Latência (<= 5s) Atingido.")
    else:
        print("Nenhuma violação detectada.")

simulate_runtime_event()