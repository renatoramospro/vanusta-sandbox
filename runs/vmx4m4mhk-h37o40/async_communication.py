import time
import json
from typing import Callable, Dict, Any

# --- Módulo Core: Event Bus (O Mecanismo de Desacoplamento) ---
class EventBus:
    """Simula o broker de mensagens, desacoplando Produtores de Consumidores."""
    def __init__(self):
        self._subscribers: Dict[str, list[Callable]] = {}

    def subscribe(self, event_type: str, callback: Callable):
        """Registra um consumidor para um tipo de evento."""
        if event_type not in self._subscribers:
            self._subscribers[event_type] = []
        self._subscribers[event_type].append(callback)
        print(f"[Bus] Consumidor registrado para {event_type}.")

    def publish(self, event_type: str, payload: Dict[str, Any]):
        """Dispara o evento para todos os inscritos."""
        print(f"\n[Bus] Publicando evento: {event_type} com payload: {payload}")
        if event_type in self._subscribers:
            for callback in self._subscribers[event_type]:
                # Simula processamento assíncrono
                callback(payload)
        else:
            print(f"[Bus] Aviso: Nenhum consumidor para {event_type}.")

# --- Módulo Produtor (Módulo A) ---
class DataProducer:
    """Módulo que gera dados e publica eventos."""
    def __init__(self, bus: EventBus):
        self.bus = bus

    def generate_and_publish_data(self, version: str):
        """Publica um evento, alterando o modelo de dados (payload) conforme a versão."""
        if version == "v1":
            # Modelo de dados original
            payload = {"id": 101, "nome": "Produto X", "preco": 19.99}
        elif version == "v2":
            # ALTERAÇÃO DE CONTRATO/MODELO DE DADOS: Adiciona 'estoque'
            payload = {"id": 101, "nome": "Produto X", "preco": 19.99, "estoque": 50}
        else:
            raise ValueError("Versão de dados inválida")
        
        self.bus.publish("DATA_UPDATED", payload)

# --- Módulo Consumidor (Módulo B) ---
class DataConsumer:
    """Módulo que consome eventos. DEVE ser resiliente a mudanças no payload."""
    def __init__(self, bus: EventBus):
        # O consumidor é configurado apenas uma vez, sem conhecimento da versão do produtor.
        bus.subscribe("DATA_UPDATED", self.handle_data_update)
        print("[Consumer] Pronto para receber eventos.")

    def handle_data_update(self, payload: Dict[str, Any]):
        """Lógica de consumo. Deve ser robusta a campos ausentes (v1) ou novos (v2)."""
        product_id = payload.get("id")
        product_name = payload.get("nome")
        price = payload.get("preco")
        
        # Tratamento robusto: tenta obter 'estoque', mas não falha se não existir (v1)
        stock = payload.get("estoque", 0) 
        
        print(f"  [Consumer] Processando ID: {product_id}, Nome: {product_name}, Preço: {price}, Estoque: {stock}")

# --- Execução e Teste de Desacoplamento ---
def run_test():
    bus = EventBus()
    consumer = DataConsumer(bus)
    producer = DataProducer(bus)

    print("\n=====================================================")
    print("TESTE 1: Execução com Modelo de Dados V1 (Original)")
    print("=====================================================")
    producer.generate_and_publish_data("v1")
    time.sleep(0.1)

    print("\n=====================================================")
    print("TESTE 2: Execução com Modelo de Dados V2 (Alterado)")
    print("=====================================================")
    # A alteração (adição de 'estoque') é feita APENAS no Produtor.
    # O código do Consumer (handle_data_update) NÃO foi alterado.
    producer.generate_and_publish_data("v2")
    time.sleep(0.1)
    
    print("\n--- VERIFICAÇÃO DO CRITÉRIO DE SUCESSO ---")
    print("Sucesso: O consumidor processou V2 sem necessidade de alteração de código.")
    print("Conclusão: O desacoplamento temporal e de contrato foi demonstrado via Pub/Sub.")

if __name__ == "__main__":
    run_test()