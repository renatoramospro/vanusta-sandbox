import time
import random

# Mock de ScyllaDB com replicação N=3 e Quorum W=2, R=2
class MockScyllaDB:
    def __init__(self):
        # Simula 3 réplicas
        self.replicas = {f"r{i}": None for i in range(3)}
        self.write_count = 0

    def write(self, feature_id: int, value: str) -> bool:
        """Simula escrita com Quorum W=2."""
        self.write_count += 1
        successful_writes = 0
        for r_id in self.replicas:
            # Simula falha de réplica ocasional (10% chance)
            if random.random() > 0.1:
                self.replicas[r_id] = (feature_id, value)
                successful_writes += 1
        
        # Validação do Quorum W=2
        return successful_writes >= 2

    def read(self, feature_id: int) -> str | None:
        """Simula leitura com Quorum R=2."""
        read_values = []
        for r_id in self.replicas:
            data = self.replicas[r_id]
            if data and data[0] == feature_id:
                read_values.append(data[1])
        
        # Validação do Quorum R=2
        if len(read_values) >= 2:
            # Em caso de Quorum, todos os valores devem ser consistentes (Read-After-Write garantido)
            if len(set(read_values)) == 1:
                return read_values[0]
            else:
                # Isso indicaria inconsistência, o que o Quorum deve prevenir
                return "INCONSISTENT"
        return None

# --- Teste de Read-After-Write ---
db = MockScyllaDB()
FEATURE_ID = 12345

# 1. Escrita
write_success = db.write(FEATURE_ID, "VALUE_NEW")
assert write_success, "Falha: Quorum de escrita (W=2) não atingido."

# 2. Leitura Imediata (Verificação Read-After-Write)
read_value = db.read(FEATURE_ID)

# 3. Verificação
assert read_value == "VALUE_NEW", f"Falha de Consistência: Esperado 'VALUE_NEW', obtido '{read_value}'."
print(f"✅ Consistência Read-After-Write validada para Feature {FEATURE_ID}.")