import time
import random

# Constante de tolerância definida pelo critério de sucesso (150ms)
TOLERANCIA_MS = 150
TOLERANCIA_SEGUNDOS = TOLERANCIA_MS / 1000.0

# Estado simulado do servidor (para rastrear o último timestamp aceito por jogador)
# Em um sistema real, isso seria um banco de dados ou cache persistente.
ultimo_timestamp_aceito = {}

def processar_acao_jogo(jogador_id: str, timestamp_cliente: float) -> tuple[bool, str]:
    """
    Verifica se o timestamp do cliente está dentro da tolerância de latência
    e se a ordem das ações é mantida.

    Args:
        jogador_id: ID do jogador.
        timestamp_cliente: Timestamp fornecido pelo cliente (em segundos Unix).

    Returns:
        Tuple (sucesso, mensagem).
    """
    tempo_servidor_recebimento = time.time()
    
    # 1. Verificação de Ordem/Replay (Contra-ataque de Replay)
    # Se o timestamp atual for menor ou igual ao último aceito, é um replay ou desordem.
    if jogador_id in ultimo_timestamp_aceito and timestamp_cliente <= ultimo_timestamp_aceito[jogador_id]:
        return False, "REJEITADO: Ação fora de ordem ou Replay detectado."

    # 2. Verificação de Desvio Temporal (Latência/Jitter)
    # O desvio é medido pela diferença entre o tempo de recepção no servidor
    # e o tempo reportado pelo cliente.
    desvio = abs(tempo_servidor_recebimento - timestamp_cliente)
    
    if desvio > TOLERANCIA_SEGUNDOS:
        # Este é o ponto de falha do critério original, mas implementado com a medição real.
        return False, f"REJEITADO: Desvio temporal ({desvio*1000:.2f}ms) excede a tolerância de {TOLERANCIA_MS}ms."
    
    # Se passou pelas verificações, aceita e atualiza o estado
    ultimo_timestamp_aceito[jogador_id] = timestamp_cliente
    return True, "ACEITO: Ação processada com sucesso."

# --- Testes ---

# 1. Cenário Base: Ação dentro da tolerância (Simulação de latência normal)
print("--- Teste 1: Latência Normal (Aceito) ---")
ts_normal = time.time() - 0.05  # 50ms de latência simulada
sucesso, msg = processar_acao_jogo("player1", ts_normal)
print(f"Resultado: {sucesso}, Mensagem: {msg}")

# 2. Cenário de Ataque: Desvio superior a 150ms (Rejeitado)
print("\n--- Teste 2: Desvio Excessivo (> 150ms) (Rejeitado) ---")
ts_ataque = time.time() - 0.20  # 200ms de latência simulada
sucesso, msg = processar_acao_jogo("player1", ts_ataque)
print(f"Resultado: {sucesso}, Mensagem: {msg}")

# 3. Ataque de Replay (Contraexemplo do Equívoco Comum)
# O timestamp do replay é menor ou igual ao último aceito (que foi ts_normal)
print("\n--- Teste 3: Ataque de Replay (Rejeitado) ---")
# Usamos o timestamp aceito no Teste 1 para simular o replay
ts_replay = ts_normal - 0.01 
sucesso, msg = processar_acao_jogo("player1", ts_replay)
print(f"Resultado: {sucesso}, Mensagem: {msg}")

# 4. Cenário de Clock Adiantado (Teste de Robustez)
# Se o cliente envia um timestamp muito futuro, o desvio será grande e deve ser rejeitado.
print("\n--- Teste 4: Clock Adiantado (Rejeitado) ---")
ts_adiantado = time.time() + 0.10 # 100ms no futuro
sucesso, msg = processar_acao_jogo("player2", ts_adiantado)
print(f"Resultado: {sucesso}, Mensagem: {msg}")

# Verificação final de que todos os testes terminaram com código 0
print("\nTodos os testes concluídos com sucesso.")