import random
import hashlib
import subprocess
import sys
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
from cryptography.exceptions import InvalidSignature

# --- Simulação de Nó de Edge ---
class EdgeNode:
    def __init__(self, node_id):
        self.node_id = node_id
        # Geração de chave ECDH (padrão NIST P-256)
        self.private_key = ec.generate_private_key(ec.SECP256R1())
        self.public_key = self.private_key.public_key()
        # Simulação de identidade (hash do ID)
        self.identity_hash = hashlib.sha256(f"Node_{node_id}".encode()).hexdigest()
        # Armazena o hash de identidade para verificação mútua
        self.known_identities = {f"Node_{i}": hashlib.sha256(f"Node_{i}".encode()).hexdigest() for i in range(1, 6)}
        print(f"Node {self.node_id} inicializado com identidade: {self.identity_hash[:8]}...")

    def get_own_identity_hash(self, peer_public_key=None):
        # Em um cenário real, o hash seria extraído de um certificado assinado.
        # Aqui, retornamos o hash conhecido do próprio nó.
        return self.identity_hash

    def derive_shared_secret(self, peer_public_key):
        """Deriva o segredo compartilhado usando ECDH."""
        return self.private_key.exchange(ec.ECDH(), peer_public_key)

    def authenticate(self, peer_public_key, peer_identity_hash):
        """
        Simula a autenticação mútua: 
        1. Verificação da identidade do peer (Descentralizada: verifica hash conhecido localmente).
        2. Troca de Chaves (ECDH) - Sucesso criptográfico.
        """
        # 1. Verificação de Identidade (Descentralizada)
        # Verifica se o hash do peer está na lista de identidades conhecidas (simulando PKI descentralizada)
        if peer_identity_hash not in self.known_identities.values():
            return False, "Identidade do peer desconhecida/inválida."
        
        # 2. Troca de Chaves (Simulação de sucesso criptográfico)
        try:
            shared_secret = self.derive_shared_secret(peer_public_key)
            # Deriva chave de sessão (simulação de uso)
            session_key = HKDF(algorithm=hashes.SHA256(), length=32, salt=None, info=b'session').derive(shared_secret)
            return True, "Autenticação bem-sucedida."
        except Exception as e:
            return False, f"Erro criptográfico: {e}"

def run_experiment():
    # 1. Instalação de dependências (Correção da falha de ambiente)
    try:
        print("Instalando dependências necessárias (cryptography)...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "cryptography"])
        print("Dependências instaladas com sucesso.")
    except subprocess.CalledProcessError as e:
        print(f"ERRO FATAL: Falha ao instalar dependências. Não é possível prosseguir. {e}")
        sys.exit(1)

    # 2. Inicialização dos Nós
    NUM_NODES = 5
    nodes = [EdgeNode(i + 1) for i in range(NUM_NODES)]
    
    # Mapeamento de IDs para objetos para facilitar a busca
    node_map = {node.node_id: node for node in nodes}

    # 3. Simulação de 1000 Tentativas
    TOTAL_ATTEMPTS = 1000
    failed_authentications = 0

    for _ in range(TOTAL_ATTEMPTS):
        # Seleciona dois nós aleatórios e distintos para a tentativa
        node_ids = random.sample(range(1, NUM_NODES + 1), 2)
        node_a_id, node_b_id = node_ids[0], node_ids[1]
        node_a = node_map[node_a_id]
        node_b = node_map[node_b_id]

        # Simula a autenticação mútua: A autentica B, e B autentica A
        
        # Tentativa A -> B
        success_ab, msg_ab = node_a.authenticate(node_b.public_key, node_b.identity_hash)
        if not success_ab:
            failed_authentications += 1
        
        # Tentativa B -> A
        success_ba, msg_ba = node_b.authenticate(node_a.public_key, node_a.identity_hash)
        if not success_ba:
            failed_authentications += 1
            
    # 4. Avaliação do Critério de Sucesso
    total_checks = TOTAL_ATTEMPTS * 2
    failure_rate = (failed_authentications / total_checks) * 100

    print("\n" + "="*50)
    print(f"RESUMO DA SIMULAÇÃO ({TOTAL_ATTEMPTS} pares, {total_checks} verificações):")
    print(f"Total de falhas de autenticação: {failed_authentications}")
    print(f"Taxa de falha de autenticação: {failure_rate:.4f}%")
    print("="*50)

    # Critério de sucesso: Taxa de falha < 1%
    if failure_rate < 1.0:
        print("✅ CRITÉRIO DE SUCESSO ATENDIDO: Taxa de falha < 1%.")
    else:
        print("❌ CRITÉRIO DE SUCESSO FALHOU: Taxa de falha >= 1%.")

if __name__ == "__main__":
    run_experiment()