import random
import hashlib
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
import time

# --- Simulação de Nó de Edge ---
class EdgeNode:
    def __init__(self, node_id):
        self.node_id = node_id
        # Geração de chave ECDH (padrão NIST P-256)
        self.private_key = ec.generate_private_key(ec.SECP256R1())
        self.public_key = self.private_key.public_key()
        # Simulação de identidade (hash do ID)
        self.identity_hash = hashlib.sha256(f"Node_{node_id}".encode()).hexdigest()
        print(f"Node {self.node_id} inicializado com identidade: {self.identity_hash[:8]}...")

    def derive_shared_secret(self, peer_public_key):
        """Deriva o segredo compartilhado usando ECDH."""
        return self.private_key.exchange(ec.ECDH(), peer_public_key)

    def authenticate(self, peer_public_key, peer_identity_hash):
        """
        Simula a autenticação mútua: 
        1. Troca de chaves (ECDH).
        2. Verificação da identidade do peer (simulando validação de certificado/assinatura).
        """
        # 1. Verificação de Identidade (Descentralizada: verifica hash conhecido localmente)
        if peer_identity_hash != self.get_own_identity_hash(peer_public_key):
            return False, "Identidade do peer inválida."
        
        # 2. Troca de Chaves (Simulação de sucesso criptográfico)
        try:
            shared_secret = self.derive_shared_secret(peer_public_key)
            # Deriva chave de sessão (simulação de uso)
            session_key = HKDF(algorithm=hashes.SHA256(), length=32, salt=None, info=b'session').derive(shared_secret)
            # Se a derivação for bem-sucedida, a autenticação criptográfica foi bem-sucedida.
            return True, f"Sessão estabelecida com chave de sessão de {len(session_key)} bytes."
        except Exception as e:
            return False, f"Erro criptográfico: {e}"

    def get_own_identity_hash(self, peer_public_key):
        """Retorna o hash de identidade esperado para este nó."""
        return self.identity_hash

# --- Execução do Experimento ---
def run_experiment():
    NUM_NODES = 5
    TOTAL_ATTEMPTS = 1000
    
    # 1. Inicializa os nós
    nodes = [EdgeNode(i) for i in range(NUM_NODES)]
    
    # Mapeamento de chaves públicas para fácil acesso
    public_keys = {node.node_id: node.public_key() for node in nodes}
    identity_hashes = {node.node_id: node.identity_hash for node in nodes}

    successful_authentications = 0
    
    print("\n--- Iniciando Simulação de Autenticação Mútua ---")
    
    for attempt in range(TOTAL_ATTEMPTS):
        # Seleciona dois nós aleatórios e distintos para a tentativa
        node_ids = random.sample(range(NUM_NODES), 2)
        node_a_id, node_b_id = node_ids[0], node_ids[1]
        
        node_a = nodes[node_a_id]
        node_b = nodes[node_b_id]
        
        # Tentativa A -> B
        peer_pub_b = public_keys[node_b_id]
        peer_id_b = identity_hashes[node_b_id]
        success_ab, msg_ab = node_a.authenticate(peer_pub_b, peer_id_b)
        
        # Tentativa B -> A (Mútua)
        peer_pub_a = public_keys[node_a_id]
        peer_id_a = identity_hashes[node_a_id]
        success_ba, msg_ba = node_b.authenticate(peer_pub_a, peer_id_a)
        
        # A autenticação mútua só é bem-sucedida se AMBAS forem bem-sucedidas
        if success_ab and success_ba:
            successful_authentications += 1
        
        # Opcional: Logar falhas para depuração, mas não para o resultado final
        # if not (success_ab and success_ba):
        #     print(f"Falha na tentativa {attempt}: AB={success_ab}, BA={success_ba}")

    # --- Resultados ---
    failure_count = TOTAL_ATTEMPTS - successful_authentications
    failure_rate = (failure_count / TOTAL_ATTEMPTS) * 100
    
    print("\n--- Relatório Final ---")
    print(f"Total de tentativas: {TOTAL_ATTEMPTS}")
    print(f"Autenticações bem-sucedidas: {successful_authentications}")
    print(f"Falhas de autenticação: {failure_count}")
    print(f"Taxa de falha: {failure_rate:.4f}%")
    
    # Critério de sucesso: Taxa de falha < 1%
    if failure_rate < 1.0:
        print("✅ CRITÉRIO DE SUCESSO ATENDIDO: Taxa de falha < 1%.")
    else:
        print("❌ CRITÉRIO DE SUCESSO FALHOU: Taxa de falha >= 1%.")

if __name__ == "__main__":
    run_experiment()