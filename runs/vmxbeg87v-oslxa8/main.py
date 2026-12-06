import hmac
import hashlib
import json

class GameServer:
    def __init__(self, secret_key: bytes):
        self.secret_key = secret_key

    def create_item(self, item_id: str, name: str, quantity: int, rarity: str) -> dict:
        """Cria os metadados do item e gera uma assinatura HMAC autorizada pelo servidor."""
        payload = {
            "item_id": item_id,
            "name": name,
            "quantity": quantity,
            "rarity": rarity
        }
        # Serializamos os dados de forma determinística
        payload_bytes = json.dumps(payload, sort_keys=True).encode('utf-8')
        signature = hmac.new(self.secret_key, payload_bytes, hashlib.sha256).hexdigest()
        
        return {
            "payload": payload,
            "signature": signature
        }

    def verify_item(self, item_packet: dict) -> bool:
        """Verifica se os metadados foram adulterados comparando o HMAC."""
        payload = item_packet["payload"]
        received_signature = item_packet["signature"]

        payload_bytes = json.dumps(payload, sort_keys=True).encode('utf-8')
        expected_signature = hmac.new(self.secret_key, payload_bytes, hashlib.sha256).hexdigest()

        # Usamos compare_digest para prevenir ataques de tempo (timing attacks)
        return hmac.compare_digest(expected_signature, received_signature)

def run_experiment():
    print("=== INICIANDO EXPERIMENTO DE INTEGRIDADE DE METADADOS (VANUSTA) ===")
    
    # 1. Configuração do Servidor com uma chave secreta segura (nunca exposta ao cliente)
    server_secret = b"chave_secreta_super_segura_do_servidor_123"
    server = GameServer(server_secret)

    # 2. Servidor cria um item legítimo
    item_legitimo = server.create_item(
        item_id="sword_01",
        name="Espada Longa de Aço",
        quantity=1,
        rarity="Comum"
    )
    print(f"[Servidor] Item criado legitimamente: {item_legitimo['payload']}")
    
    # Servidor valida o item legítimo (Deve passar)
    is_valid_legit = server.verify_item(item_legitimo)
    print(f"[Protocolo] Verificação de item legítimo: {'SUCESSO (Aprovado)' if is_valid_legit else 'FALHA (Incorreto)'}")
    assert is_valid_legit == True, "Erro: Item legítimo foi rejeitado incorretamente!"

    # 3. ATACANTE tenta manipular os metadados (Ataque de adulteração de quantidade e raridade)
    item_manipulado = {
        "payload": {
            "item_id": "sword_01",
            "name": "Espada Longa de Aço",
            "quantity": 9999,  # Modificado sem autorização! Chave corrigida com aspas.
            "rarity": "Lendario" # Modificado sem autorização!
        },
        "signature": item_legitimo["signature"] # Mantém a assinatura antiga capturada
    }
    print(f"\n[Atacante] Tentativa de inventar dados: {item_manipulado['payload']}")

    # 4. Servidor valida o item manipulado (Deve rejeitar 100%)
    is_valid_malicious = server.verify_item(item_manipulado)
    print(f"[Protocolo] Verificação de item manipulado: {'ACEITO (ALERTA DE SEGURANÇA!)' if is_valid_malicious else 'REJEITADO COM SUCESSO'}")
    assert is_valid_malicious == False, "Falha crítica: O protocolo aceitou um item manipulado!"

    # 5. CONTRAEXEMPLO: O que acontece se o sistema confiar apenas no cliente (sem HMAC)?
    print("\n[Contraexemplo] Simulando sistema INSEGURO (sem verificação de HMAC):")
    sistema_inseguro_aceita = True # O jogo confia cegamente no dicionário recebido
    if sistema_inseguro_aceita:
        print(f"-> Sistema inseguro aceitou a quantidade {item_manipulado['payload']['quantity']} do atacante!")
        print("-> Resultado: Vulnerabilidade de duplicação/modificação de itens explorada com sucesso.")

    print("\n=== EXPERIMENTO CONCLUÍDO COM SUCESSO ===")

if __name__ == "__main__":
    run_experiment()