import hmac
import hashlib
import time
import uuid

class InventoryValidationError(Exception):
    """Exceção levantada quando ocorre uma violação de integridade no inventário."""
    pass

class ServerInventoryAuthority:
    """
    Autoridade de Servidor responsável por emitir estados de inventário assinados
    e gerenciar nonces para proteção contra replay.
    """
    def __init__(self, secret_key: bytes):
        self.secret_key = secret_key
        # Armazena o último nonce processado por usuário para replay protection
        self.user_nonces = {}
        # Histórico de incidentes para auditoria
        self.security_incidents = []

    def _generate_signature(self, payload: str) -> str:
        """Gera um HMAC-SHA256 para o payload utilizando a chave secreta do servidor."""
        return hmac.new(self.secret_key, payload.encode('utf-8'), hashlib.sha256).hexdigest()

    def create_inventory_state(self, user_id: str, items: dict) -> dict:
        """
        Cria um novo estado de inventário autorizado pelo servidor.
        O payload inclui user_id, itens, um timestamp e um nonce único.
        """
        nonce = str(uuid.uuid4())
        timestamp = int(time.time())
        
        # Ordenação dos itens para garantir consistência no hash
        items_str = str(sorted(items.items()))
        payload = f"{user_id}:{items_str}:{timestamp}:{nonce}"
        signature = self._generate_signature(payload)

        return {
            "user_id": user_id,
            "items": items,
            "timestamp": timestamp,
            "nonce": nonce,
            "signature": signature
        }

    def verify_and_update_inventory(self, client_state: dict) -> bool:
        """
        Valida a integridade do inventário enviado pelo cliente:
        1. Verifica a assinatura criptográfica do servidor.
        2. Aplica replay protection validando o nonce (deve ser único e estrito).
        3. Verifica a validade do timestamp (proteção contra atrasos excessivos).
        """
        user_id = client_state.get("user_id")
        items = client_state.get("items")
        timestamp = client_state.get("timestamp")
        nonce = client_state.get("nonce")
        received_signature = client_state.get("signature")

        # Validação básica de campos obrigatórios
        if not all([user_id, items is not None, timestamp, nonce, received_signature]):
            self._log_incident(user_id, "Campos ausentes no payload do inventário.")
            raise InventoryValidationError("Payload incompleto.")

        # Verificação de Timestamp (ex: expira em 30 segundos)
        current_time = int(time.time())
        if abs(current_time - timestamp) > 30:
            self._log_incident(user_id, f"Timestamp expirado ou no futuro: {timestamp}")
            raise InventoryValidationError("Transação expirada.")

        # Replay Protection: Verificar se o nonce já foi utilizado
        last_nonce = self.user_nonces.get(user_id)
        if last_nonce == nonce:
            self._log_incident(user_id, f"Tentativa de Replay detectada com nonce: {nonce}")
            raise InventoryValidationError("Replay attack detectado: nonce reutilizado.")

        # Recriação do payload para conferência da assinatura
        items_str = str(sorted(items.items()))
        payload = f"{user_id}:{items_str}:{timestamp}:{nonce}"
        expected_signature = self._generate_signature(payload)

        # Comparação em tempo constante para evitar timing attacks
        if not hmac.compare_digest(expected_signature, received_signature):
            self._log_incident(user_id, "Assinatura criptográfica inválida (tentativa de adulteração).")
            raise InventoryValidationError("Assinatura inválida: o estado foi modificado no cliente.")

        # Atualiza o nonce do usuário após sucesso
        self.user_nonces[user_id] = nonce
        return True

    def _log_incident(self, user_id: str, reason: str):
        incident = {
            "user_id": user_id,
            "timestamp": time.time(),
            "reason": reason
        }
        self.security_incidents.append(incident)
        print(f"[ALERTA DE SEGURANÇA] Incidente registrado para {user_id}: {reason}")

# --- Demonstração Prática e Testes Automatizados ---
if __name__ == "__main__":
    SERVER_SECRET = b"chave_secreta_super_segura_do_servidor"
    server = ServerInventoryAuthority(SERVER_SECRET)

    user = "player_123"
    initial_items = {"gold": 100, "sword": 1}

    print("1. Servidor emite estado de inventário legítimo...")
    valid_state = server.create_inventory_state(user, initial_items)
    print(f"Estado gerado: {valid_state}\n")

    print("2. Testando validação com estado legítimo...")
    assert server.verify_and_update_inventory(valid_state) == True
    print("Sucesso: Estado legítimo aceito.\n")

    print("3. Contraexemplo: Cliente tenta adulterar o inventário (adicionando gold)...")
    tampered_state = valid_state.copy()
    tampered_state["items"] = {"gold": 99999, "sword": 1} # Cliente hackeou a memória local
    try:
        server.verify_and_update_inventory(tampered_state)
    except InventoryValidationError as e:
        print(f"Sucesso: Tentativa de adulteração rejeitada com erro -> {e}\n")

    print("4. Contraexemplo: Ataque de Replay (reenviando o pacote antigo legítimo)...")
    try:
        server.verify_and_update_inventory(valid_state)
    except InventoryValidationError as e:
        print(f"Sucesso: Replay attack rejeitado com erro -> {e}\n")

    print("5. Resumo de incidentes de segurança registrados:")
    for inc in server.security_incidents:
        print(f" - Usuário: {inc['user_id']} | Motivo: {inc['reason']}")