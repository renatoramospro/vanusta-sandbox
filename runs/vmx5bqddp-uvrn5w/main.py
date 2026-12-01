from enum import Enum

# 1. Modelagem de Estado (FSM)
class Estado(Enum):
    PENDENTE = "PENDENTE"
    PROCESSANDO = "PROCESSANDO"
    CONCLUIDO = "CONCLUIDO"
    FALHA = "FALHA"

# 2. Definição de Eventos
class Evento(Enum):
    INICIAR = "INICIAR"
    EVENTO_PROCESSAMENTO_OK = "EVENTO_PROCESSAMENTO_OK"
    ERRO_PROCESSAMENTO = "ERRO_PROCESSAMENTO"

# 3. Fluxo Core (Orquestrador)
class FluxoCore:
    def __init__(self):
        self.estado = Estado.PENDENTE
        print(f"Fluxo inicializado no estado: {self.estado.value}")

    def receber_evento(self, evento: Evento):
        print(f"\nRecebido evento: {evento.value} no estado atual: {self.estado.value}")
        
        # Lógica de Negócio Baseada em Eventos (Transição de Estado)
        if self.estado == Estado.PENDENTE and evento == Evento.INICIAR:
            self.estado = Estado.PROCESSANDO
            print("-> Transição: PENDENTE -> PROCESSANDO")
        
        elif self.estado == Estado.PROCESSANDO and evento == Evento.EVENTO_PROCESSAMENTO_OK:
            self.estado = Estado.CONCLUIDO
            print("-> Transição: PROCESSANDO -> CONCLUIDO (Estado Final Esperado)")
        
        elif self.estado == Estado.PROCESSANDO and evento == Evento.ERRO_PROCESSAMENTO:
            self.estado = Estado.FALHA
            print("-> Transição: PROCESSANDO -> FALHA")
        
        else:
            print(f"-> Nenhuma transição válida para {evento.value} no estado {self.estado.value}")

# --- Teste de Orquestração ---
def executar_teste():
    fluxo = FluxoCore()
    
    # Cenário de Sucesso (Caminho esperado)
    fluxo.receber_evento(Evento.INICIAR)
    fluxo.receber_evento(Evento.EVENTO_PROCESSAMENTO_OK)
    
    estado_final_esperado = Estado.CONCLUIDO
    
    # Assertiva de Estado Final
    if fluxo.estado == estado_final_esperado:
        print(f"\n[SUCESSO] O fluxo atingiu o estado final esperado ({estado_final_esperado.value}).")
    else:
        print(f"\n[FALHA] Esperado {estado_final_esperado.value}, mas obteve {fluxo.estado.value}.")

# Ataque ao Equívoco Comum: "O estado pode ser inferido apenas pelo último evento recebido."
def testar_equivo_comum():
    print("\n--- Testando Equívoco Comum ---")
    fluxo_errado = FluxoCore()
    
    # 1. Inicia
    fluxo_errado.receber_evento(Evento.INICIAR) # Estado: PROCESSANDO
    
    # 2. Recebe um evento irrelevante para a transição final, mas que não é o esperado
    fluxo_errado.receber_evento(Evento.INICIAR) # Estado permanece PROCESSANDO (sem transição válida)
    
    # 3. Recebe o evento de sucesso
    fluxo_errado.receber_evento(Evento.EVENTO_PROCESSAMENTO_OK) # Estado: CONCLUIDO
    
    # Se inferíssemos apenas pelo último evento (EVENTO_PROCESSAMENTO_OK), estaríamos corretos.
    # MAS, se o estado inicial fosse FALHA, e o último evento fosse EVENTO_PROCESSAMENTO_OK,
    # a lógica baseada em estado (FSM) impediria a transição.
    
    # Simulação de estado inicial incorreto para provar o erro:
    fluxo_falso = FluxoCore()
    fluxo_falso.estado = Estado.FALHA # Forçando o estado incorreto
    
    print(f"Estado forçado: {fluxo_falso.estado.value}")
    fluxo_falso.receber_evento(Evento.EVENTO_PROCESSAMENTO_OK) # Não deve transicionar
    
    if fluxo_falso.estado == Estado.FALHA:
        print("[CORRETO] O estado permanece FALHA, provando que o estado atual (FSM) é necessário, não apenas o último evento.")
    else:
        print("[FALHA] O estado transicionou incorretamente.")

if __name__ == "__main__":
    executar_teste()
    testar_equivo_comum()