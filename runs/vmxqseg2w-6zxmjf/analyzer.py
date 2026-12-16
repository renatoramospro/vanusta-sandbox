import collections

class CacheMissAnalyzer:
    def __init__(self, threshold=1000, skid_window=16):
        self.threshold = threshold
        self.skid_window = skid_window # bytes de tolerância para o skid

    def analyze(self, samples, ground_truth):
        """
        samples: lista de (ip_address, count)
        ground_truth: set de endereços que SÃO críticos
        """
        # Agrupamento por janela de skid (simulando a incerteza do hardware)
        detected = set()
        for ip, count in samples:
            if count >= self.threshold:
                # O skid faz o IP variar; agrupamos por proximidade
                base_ip = (ip // self.skid_window) * self.skid_window
                detected.add(base_ip)
        
        # Cálculo de métricas
        true_positives = len(detected.intersection(ground_truth))
        precision = true_positives / len(detected) if detected else 0
        recall = true_positives / len(ground_truth) if ground_truth else 0
        
        return {"precision": precision, "recall": recall, "detected": detected}

# Benchmark Simulado: Loop de 1000 iterações com cache thrashing
# Endereços 0x100 e 0x200 são os pontos críticos (ground truth)
ground_truth = {0x100, 0x200}
samples = [
    (0x105, 1200), # Skid de 5 bytes em relação a 0x100
    (0x202, 1500), # Skid de 2 bytes em relação a 0x200
    (0x300, 100)   # Ruído abaixo do threshold
]

analyzer = CacheMissAnalyzer(threshold=1000, skid_window=16)
results = analyzer.analyze(samples, ground_truth)

print(f"Métricas: {results}")
assert results['precision'] >= 0.95, "Precisão abaixo de 95%"
assert results['recall'] >= 0.95, "Recall abaixo de 95%"