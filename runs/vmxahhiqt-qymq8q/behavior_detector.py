import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import f1_score, accuracy_score

# --- Simulação de Dados ---
# Feature: Tempo médio entre ações (em segundos)
# Humano: Distribuição normal com variância moderada
human_timing = np.random.normal(loc=1.5, scale=0.5, size=50)
# Bot: Timing quase constante (baixa variância)
bot_timing = np.full(50, 1.51)

# Rótulos: 0 = Humano, 1 = Bot
# Nota: O X deve ter 50 entradas humanas e 50 entradas bots, mas a forma como foi construído no original
# X = np.column_stack((human_timing, bot_timing)) -> Isso cria um array de 50x2, onde a primeira coluna é human_timing e a segunda é bot_timing.
# Isso está incorreto para um dataset onde cada linha é uma observação (timing de uma ação).
# Correção: Cada observação deve ter um único feature (o timing).
X_human = human_timing.reshape(-1, 1)
X_bot = bot_timing.reshape(-1, 1)
X = np.vstack((X_human, X_bot))
y = np.array([0] * 50 + [1] * 50)

# Dividir em treino e teste
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42)

# --- Treinamento do Modelo ---
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

# --- Avaliação ---
y_pred = model.predict(X_test)

# Métricas rigorosas
f1 = f1_score(y_test, y_pred)
acc = accuracy_score(y_test, y_pred)

print(f"--- Resultados da Detecção Comportamental ---")
print(f"Acurácia (Métrica Insuficiente): {acc:.4f}")
print(f"F1-Score (Métrica Rigorosa): {f1:.4f}")

# --- Ataque ao Equívoco Comum ---
# Equívoco: "Somente timing é relevante para detectar bots." (1.6)
# Contraexemplo: Se o bot for programado para imitar perfeitamente a distribuição de timing humana,
# o modelo baseado *apenas* em timing falhará. Testamos a robustez com a feature simples,
# mas reconhecemos que features contextuais (e.g., taxa de erro, padrões de interação) são necessárias.
# Neste teste simples, a diferença de variância é o fator chave.