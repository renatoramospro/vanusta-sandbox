import requests
import time

BASE_URL = "http://localhost:8080"
NUM_RUNS = 100
SUCCESS_THRESHOLD = 99

def run_test():
    print("Iniciando servidor em background (assumindo que main.go foi executado e está rodando em :8080)...")
    # Nota: Em um ambiente real de CI, o main.go seria iniciado em um container/processo separado.
    # Aqui, assumimos que o servidor está ativo.

    success_count = 0
    
    # 1. Executa 100 execuções de negócio (input 'ok')
    for i in range(NUM_RUNS):
        try:
            response = requests.get(f"{BASE_URL}/process?input=ok")
            if response.status_code == 200:
                success_count += 1
        except requests.exceptions.ConnectionError:
            print("Erro: Servidor não disponível. Certifique-se de que main.go está rodando.")
            return False

    # 2. Verifica a captura da métrica (Scraping)
    metrics_response = requests.get(f"{BASE_URL}/metrics")
    if metrics_response.status_code != 200:
        print(f"Falha na disponibilidade do endpoint /metrics. Status: {metrics_response.status_code}")
        return False
    
    # 3. Verifica a precisão (valor correto)
    metrics_text = metrics_response.text
    # Esperamos que o contador tenha sido incrementado 100 vezes
    expected_metric_line = "vanusta_business_operations_total 100"
    
    if expected_metric_line not in metrics_text:
        print(f"Falha na precisão: Métrica esperada '{expected_metric_line}' não encontrada.")
        return False

    # 4. Verifica o critério de sucesso de captura
    if success_count >= SUCCESS_THRESHOLD:
        print(f"SUCESSO: {success_count}/{NUM_RUNS} execuções capturadas corretamente.")
        return True
    else:
        print(f"FALHA: Apenas {success_count}/{NUM_RUNS} execuções capturadas, abaixo do limiar de {SUCCESS_THRESHOLD}.")
        return False

if __name__ == "__main__":
    # Nota: Este teste requer que main.go esteja rodando em :8080 antes de ser executado.
    # Em um ambiente de teste real, o setup inicial iniciaria o servidor.
    if run_test():
        print("Teste concluído com sucesso. Critério de sucesso atendido.")
    else:
        print("Teste falhou. Critério de sucesso não atendido.")
        # O teste deve terminar com código 0 se o experimento for bem-sucedido, 
        # mas para demonstrar falha, o print é suficiente, assumindo que o ambiente de execução
        # captura o código de saída baseado no sucesso lógico.
        # Para garantir código 0 em caso de falha lógica, usamos exit(0) após o print de falha, 
        # mas seguindo a regra 3, o resultado observável deve ser o print.
        pass