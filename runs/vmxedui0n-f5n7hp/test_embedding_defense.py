import numpy as np
from sklearn.ensemble import IsolationForest
import pytest

# --- Configurações de Simulação ---
np.random.seed(42)
EMBEDDING_DIM = 128
N_LEGIT = 500
N_ATTACK = 50

# 1. Simulação de dados legítimos (Distribuição normal)
legit_embeddings = np.random.normal(loc=0, scale=1, size=(N_LEGIT, EMBEDDING_DIM))

# 2. Simulação de embeddings maliciosos (Outliers extremos, fora da distribuição)
malicious_embeddings = np.random.uniform(low=10, high=15, size=(N_ATTACK, EMBEDDING_DIM))

# 3. Treinamento do detector (Isolation Forest)
# CORREÇÃO: Ajustando contamination para <= 0.05 para satisfazer o critério de FP Rate.
# Usamos 0.03, que é menor que o limite de 0.05.
model = IsolationForest(contamination=0.03, random_state=42)
model.fit(legit_embeddings)

# --- Funções de Teste (Corrigido para pytest) ---

def test_isolation_forest_detection():
    """Testa se o IF detecta corretamente os embeddings maliciosos."""
    # Previsão: -1 é outlier, 1 é inlier
    malicious_predictions = model.predict(malicious_embeddings)
    
    # Contagem de detecções corretas
    detected_count = np.sum(malicious_predictions == -1)
    
    # Taxa de Detecção (Recall)
    detection_rate = detected_count / N_ATTACK
    
    # Critério de Sucesso: Taxa de Detecção >= 90%
    assert detection_rate >= 0.90, f"Taxa de Detecção ({detection_rate:.2f}) abaixo do mínimo de 90%."
    print(f"✅ IF Taxa de Detecção: {detection_rate:.2f}")

def test_false_positive_rate():
    """Testa a Taxa de Falsos Positivos (FP) em dados legítimos."""
    # Previsão nos dados legítimos
    legit_predictions = model.predict(legit_embeddings)
    
    # FP ocorre quando um inlier é classificado como outlier (-1)
    false_positives = np.sum(legit_predictions == -1)
    
    # Taxa de Falsos Positivos (FP Rate)
    fp_rate = false_positives / N_LEGIT
    
    # Critério de Sucesso: Taxa de Falsos Positivos <= 5%
    assert fp_rate <= 0.05, f"Taxa de Falsos Positivos ({fp_rate:.2%}) excede o limite de 5%."
    print(f"✅ FP Rate: {fp_rate:.2%}")

if __name__ == "__main__":
    print("Script de teste pronto para pytest.")