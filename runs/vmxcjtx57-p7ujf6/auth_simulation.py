import random
import hashlib
import hmac
import time

# --- Simulação de Nó de Edge (Usando apenas bibliotecas padrão) ---
class EdgeNode:
    def __init__(self, node_id):
        self.node_id = node_id
        # Simulação de chave privada/pública: Usamos um segredo derivado do ID
        self.shared_secret_seed = hashlib.sha256(f"Node_{node_id}_SECRET".encode()).digest()
        # Simulação de identidade (hash do ID)
        self.identity_hash = hashlib.sha256(f"Node_{node_id}".encode()).hexdigest()
        # Armazena os hashes de identidade conhecidos (Descentralização)
        self.known_identities = {f"Node_{i}": hashlib.sha256(f"Node_{i}".encode()).hexdigest() for i in range(1, 6)}
        print(f"Node {self.node_id} inicializado com identidade: {self.identity_hash[:8]}...")

    def get_own_identity_hash(self):
        return self.identity_hash

    def generate_auth_token(self, peer_id):
        """Gera um token HMAC simulando a prova de posse de chave."""
        # O segredo usado para o HMAC é derivado do nosso segredo e do ID do peer
        key = hashlib.sha256(self.shared_secret_seed + peer_id.encode()).digest()
        timestamp = str(time.time()).encode()
        # O token é HMAC(key, timestamp)
        return hmac.new(key, timestamp, hashlib.sha256).hexdigest()

    def authenticate(self, peer_id, peer_identity_hash, auth_token):
        """Autenticação Mútua Descentralizada (Verificação de Identidade + Prova de Posse)."""
        
        # 1. Verificação de Identidade Descentralizada (Zero Trust)
        if peer_identity_hash not in self.known_identities.values():
            print(f"❌ Falha de Autenticação (ID): Nó {self.node_id} não conhece a identidade de {peer_id}.")
            return False
        
        # 2. Verificação da Prova de Posse (Simulação de mTLS/ECDH)
        # O nó deve ser capaz de recriar o token esperado para o peer_id
        expected_token = self.generate_auth_token(peer_id)
        
        if hmac.compare_digest(auth_token, expected_token):
            # Sucesso: Identidade conhecida E prova de posse validada
            return True
        else:
            print(f"❌ Falha de Autenticação (Token): Nó {self.node_id} rejeitou o token de {peer_id}.")
            return False

def run_experiment():
    NODES = {i: EdgeNode(i) for i in range(1, 6)}
    TOTAL_ATTEMPTS = 1000
    failed_authentications = 0

    print("\n--- Iniciando Simulação de 1000 Tentativas de Autenticação Mútua ---")

    for _ in range(TOTAL_ATTEMPTS):
        # Simula uma tentativa aleatória entre dois nós (N1 <-> N2)
        node_a_id = random.randint(1, 5)
        node_b_id = random.randint(1, 5)
        
        if node_a_id == node_b_id:
            continue

        node_a = NODES[node_a_id]
        node_b = NODES[node_b_id]

        # --- Tentativa A -> B ---
        # A gera o token para B, e B verifica
        token_a_to_b = node_a.generate_auth_token(f"Node_{node_b_id}")
        
        # B tenta autenticar A
        success_ab = node_b.authenticate(
            peer_id=f"Node_{node_a_id}", 
            peer_identity_hash=node_a.get_own_identity_hash(), 
            auth_token=token_a_to_b
        )
        if not success_ab:
            failed_authentications += 1

        # --- Tentativa B -> A ---
        # B gera o token para A, e A verifica
        token_b_to_a = node_b.generate_auth_token(f"Node_{node_a_id}")
        
        # A tenta autenticar B
        success_ba = node_a.authenticate(
            peer_id=f"Node_{node_b_id}", 
            peer_identity_hash=node_b.get_own_identity_hash(), 
            auth_token=token_b_to_a
        )
        if not success_ba:
            failed_authentications += 1
            
    # --- Critério de Sucesso ---
    failure_rate = (failed_authentications / (TOTAL_ATTEMPTS * 2)) * 100
    print("\n--- Resultado Final ---")
    print(f"Total de tentativas de verificação: {TOTAL_ATTEMPTS * 2}")
    print(f"Total de falhas de autenticação: {failed_authentications}")
    print(f"Taxa de falha de autenticação: {failure_rate:.4f}%")

    if failure_rate < 1.0:
        print("✅ CRITÉRIO DE SUCESSO ATINGIDO: Taxa de falha < 1%.")
        return 0
    else:
        print("❌ CRITÉRIO DE SUCESSO FALHOU: Taxa de falha >= 1%.")
        return 1

if __name__ == "__main__":
    sys.exit(run_experiment())