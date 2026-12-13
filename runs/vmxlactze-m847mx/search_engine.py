import re
import math
import time
import unicodedata
from collections import Counter, defaultdict

# Stop words comuns em português (já sem acento para consistência)
STOP_WORDS = {
    "de", "a", "o", "que", "e", "do", "da", "em", "um", "para", "e", "com", 
    "nao", "uma", "os", "no", "se", "na", "por", "mais", "as", "dos", "como", 
    "mas", "foi", "ao", "ele", "das", "seu", "sua", "ou", "quando", "muito", 
    "nos", "ja", "esta", "tambem", "so", "pelo", "pela", "ate", "ser", "tem", 
    "lhe", "deles", "essas", "esses", "pelas", "pelos", "este", "esse", "esta", 
    "essa", "num", "numa", "acao", "acoes"
}

def remove_accents(text):
    """Remove diacríticos (acentos) normalizando para NFD e filtrando marcas diacríticas."""
    nfkd = unicodedata.normalize('NFKD', text)
    return "".join([c for c in nfkd if not unicodedata.combining(c)])

def simple_stemmer(word):
    """Stemmer heurístico robusto para o português (compatível com texto desacentuado)."""
    # Sufixos ajustados para formas sem acento (ex: 'coes', 'cao')
    suffixes = [
        "adores", "adoras", "mente", "ando", "endo", "indo", "adas", "idos", 
        "adora", "coes", "cao", "aes", "ista", "icos", "icas", "ica", "ico", 
        "ada", "ido", "ar", "er", "ir", "es", "as", "os"
    ]
    for suffix in suffixes:
        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            return word[:-len(suffix)]
    
    # Redução simples de plural/singular final se houver vogal/s
    if word.endswith('s') and len(word) > 3:
        return word[:-1]
        
    return word

def tokenize(text):
    """Tokeniza o texto: converte para minúsculas, remove acentos, extrai tokens (mantendo 1 caractere) e aplica stemming."""
    if not isinstance(text, str):
        return []
    # 1. Minúsculas e remoção de acentos primeiro
    text_clean = remove_accents(text.lower())
    # 2. Extrai tokens (palavras e caracteres isolados como 'c', 'd')
    tokens = re.findall(r'\b\w+\b', text_clean)
    # 3. Remove stop words e aplica stemming
    filtered = [simple_stemmer(token) for token in tokens if token not in STOP_WORDS]
    return filtered

class InvertedIndexBM25:
    def __init__(self, k1=1.5, b=0.75):
        self.k1 = k1
        self.b = b
        self.index = defaultdict(list)  # term -> list of (doc_id, term_freq)
        self.doc_lengths = {}         # doc_id -> total_tokens
        self.doc_freqs = defaultdict(int) # term -> number of docs containing term
        self.documents = {}           # doc_id -> original text
        self.avgdl = 0.0
        self.N = 0

    def add_document(self, doc_id, text):
        self.documents[doc_id] = text
        tokens = tokenize(text)
        self.doc_lengths[doc_id] = len(tokens)
        
        term_counts = Counter(tokens)
        for term, freq in term_counts.items():
            self.index[term].append((doc_id, freq))
            self.doc_freqs[term] += 1

    def finalize(self):
        self.N = len(self.documents)
        if self.N > 0:
            self.avgdl = sum(self.doc_lengths.values()) / self.N
        else:
            self.avgdl = 0.0

    def search(self, query, top_k=10):
        query_tokens = tokenize(query)
        scores = defaultdict(float)
        
        for term in query_tokens:
            if term not in self.index:
                continue
            
            # IDF clássico BM25
            df = self.doc_freqs[term]
            idf = math.log(1.0 + (self.N - df + 0.5) / (df + 0.5))
            
            for doc_id, tf in self.index[term]:
                dl = self.doc_lengths[doc_id]
                # Normalização do comprimento do documento
                numerator = tf * (self.k1 + 1)
                denominator = tf + self.k1 * (1 - self.b + self.b * (dl / self.avgdl))
                scores[doc_id] += idf * (numerator / denominator)
                
        ranked_docs = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        return ranked_docs[:top_k]

# ==========================================
# TESTES AUTOMATIZADOS E VALIDAÇÃO DE ESCALA
# ==========================================
print("Iniciando bateria de testes corretivos e validação de escala...")

# 1. Teste de tokens de 1 caractere (vitamina C / D)
idx_test = InvertedIndexBM25()
idx_test.add_document("doc_c", "Ingestão diária de vitamina C é essencial.")
idx_test.add_document("doc_d", "Ingestão diária de vitamina D é essencial.")
idx_test.finalize()

res_c = idx_test.search("vitamina c")
print(f"Consulta 'vitamina c' retornou: {res_c[0][0] if res_c else 'nenhum'}")
assert len(res_c) > 0 and res_c[0][0] == "doc_c", "Falha no teste de token de 1 caractere!"

# 2. Teste de remoção de acentos (cooperacao -> acordo)
idx_acc = InvertedIndexBM25()
idx_acc.add_document("doc_acordo", "Houve cooperação internacional no projeto.")
idx_acc.finalize()

res_acc = idx_acc.search("cooperacao")
print(f"Consulta sem acento 'cooperacao' encontrou documento com acento: {res_acc[0][0] if res_acc else 'nenhum'}")
assert len(res_acc) > 0 and res_acc[0][0] == "doc_acordo", "Falha na normalização de acentos!"

# 3. Teste de Stemming unificado (documento, documentos, documentação)
idx_stem = InvertedIndexBM25()
idx_stem.add_document("doc_doc", "A documentação técnica foi enviada em vários documentos.")
idx_stem.finalize()

res_stem = idx_stem.search("documento")
print(f"Consulta 'documento' encontrou por stemming: {res_stem[0][0] if res_stem else 'nenhum'}")
assert len(res_stem) > 0 and res_stem[0][0] == "doc_doc", "Falha no stemmer heurístico unificado!"

# 4. Validação formal em escala: 10.000 documentos e 50 consultas
print("\nGerando corpus de 10.000 documentos para teste de escala...")
large_index = InvertedIndexBM25()
for i in range(10000):
    doc_id = f"doc_{i}"
    if i == 0:
        text = "arquitetura de sistemas distribuídos e de alta performance"
    elif i == 1:
        text = "indexação invertida e motores de busca baseados em BM25"
    elif i == 2:
        text = "processamento de linguagem natural e tokenização de textos"
    else:
        text = f"documento técnico número {i} contendo dados aleatórios sobre computação e programação"
    
    large_index.add_document(doc_id, text)

large_index.finalize()

# Definindo 50 consultas de referência com documentos-alvo esperados no top 10
queries_to_test = [
    ("arquitetura de sistemas", "doc_0"),
    ("indexação invertida BM25", "doc_1"),
    ("tokenização de textos", "doc_2"),
]
for i in range(47):
    queries_to_test.append((f"documento técnico número {i+3}", f"doc_{i+3}"))

hit_count = 0
latencies = []

for query, target_doc in queries_to_test:
    start = time.perf_counter()
    results = large_index.search(query, top_k=10)
    duration = (time.perf_counter() - start) * 1000
    latencies.append(duration)
    
    top_docs = [doc_id for doc_id, score in results]
    if target_doc in top_docs:
        hit_count += 1

recall_at_10 = hit_count / len(queries_to_test)
median_latency = sorted(latencies)[len(latencies) // 2]

print(f"\nResultados da Avaliação em Escala (10k docs, {len(queries_to_test)} consultas):")
print(f" - Recall@10: {recall_at_10:.2f} (Meta: >= 0.85)")
print(f" - Tempo mediano de consulta: {median_latency:.4f} ms (Meta: < 50ms)")

assert recall_at_10 >= 0.85, f"Falha: Recall@10 ({recall_at_10}) abaixo de 0.85!"
assert median_latency < 50.0, f"Falha: Tempo mediano ({median_latency}ms) acima de 50ms!"

print("\n[TODOS OS TESTES E CORREÇÕES EXECUTADOS COM SUCESSO]")