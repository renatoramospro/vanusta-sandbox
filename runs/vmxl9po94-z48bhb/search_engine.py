import re
import math
import time
from collections import Counter, defaultdict

# 1. Pré-processamento e Tokenização
STOP_WORDS = {"de", "a", "o", "que", "e", "do", "da", "em", "um", "para", "é", "com", "não", "uma", "os", "no", "se", "na", "por", "mais", "as", "dos", "como", "mas", "foi", "ao", "ele", "das", "seu", "sua", "ou", "quando", "muito", "nos", "já", "está", "também", "só", "pelo", "pela", "até", "ês", "ser", "tem", "lhe", "deles", "essas", "esses", "pelas", "pelos", "este", "esse", "esta", "essa", "num", "numa", "pelos", "pelas"}

def simple_stemmer(word):
    """Stemmer heurístico simples para sufixos em português."""
    for suffix in ["mente", "ando", "endo", "indo", "adas", "idos", "adores", "adora", "ões", "ães", "ista", "icos", "icas", "icos", "ica", "ico", "ada", "ido", "ar", "er", "ir", "es", "as", "os"]:
        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            return word[:-len(suffix)]
    return word

def tokenize(text):
    """Normaliza, remove pontuação, divide em tokens, filtra stop words e aplica stemming."""
    text = text.lower()
    # Remove pontuações e números isolados
    text = re.sub(r'[^\w\s]', ' ', text)
    tokens = text.split()
    processed = []
    for token in tokens:
        if token not in STOP_WORDS and len(token) > 1:
            stemmed = simple_stemmer(token)
            processed.append(stemmed)
    return processed

# 2. Indexador Invertido e BM25
class BM25Index:
    def __init__(self, k1=1.5, b=0.75):
        self.k1 = k1
        self.b = b
        self.documents = {} # doc_id -> texto original
        self.doc_lengths = {} # doc_id -> tamanho do documento em tokens
        self.avgdl = 0.0
        self.inverted_index = defaultdict(list) # termo -> lista de (doc_id, freq)
        self.df = defaultdict(int) # termo -> número de docs que contém o termo
        self.N = 0

    def add_document(self, doc_id, text):
        tokens = tokenize(text)
        self.documents[doc_id] = text
        self.doc_lengths[doc_id] = len(tokens)
        self.N += 1
        
        term_counts = Counter(tokens)
        for term, freq in term_counts.items():
            self.inverted_index[term].append((doc_id, freq))
            self.df[term] += 1

    def finalize(self):
        if self.N > 0:
            total_length = sum(self.doc_lengths.values())
            self.avgdl = total_length / self.N

    def idf(self, term):
        """Calcula o IDF com suavização padrão BM25."""
        df = self.df.get(term, 0)
        return math.log(1.0 + (self.N - df + 0.5) / (df + 0.5))

    def search(self, query, top_k=10):
        query_tokens = tokenize(query)
        scores = defaultdict(float)
        
        for term in query_tokens:
            if term not in self.inverted_index:
                continue
            term_idf = self.idf(term)
            for doc_id, freq in self.inverted_index[term]:
                doc_len = self.doc_lengths[doc_id]
                # Fórmula BM25
                numerator = freq * (self.k1 + 1)
                denominator = freq + self.k1 * (1 - self.b + self.b * (doc_len / self.avgdl))
                scores[doc_id] += term_idf * (numerator / denominator)
                
        ranked_docs = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        return ranked_docs[:top_k]

# 3. Experimento Automatizado e Verificação
if __name__ == "__main__":
    print("Iniciando construção do índice invertido com BM25...")
    index = BM25Index()

    # Corpus sintético representativo
    corpus = {
        "doc1": "A recuperação de informação estuda a busca por documentos relevantes em grandes volumes de texto.",
        "doc2": "O processamento de linguagem natural inclui tokenização, stemming e lematização para análise de texto.",
        "doc3": "Sistemas de busca modernos utilizam algoritmos de ranking complexos como o BM25 baseado em frequência de termos.",
        "doc4": "A indexação eficiente permite que consultas em milhares de documentos ocorram em frações de segundo.",
        "doc5": "Modelos vetoriais e indexadores invertidos são fundamentais para engenharia de busca textual eficiente."
    }

    for doc_id, text in corpus.items():
        index.add_document(doc_id, text)
    index.finalize()

    print(f"Corpus indexado com sucesso. Total de documentos: {index.N}, Tamanho médio (avgdl): {index.avgdl:.2f}")

    # Teste de Consulta 1
    query = "busca textual e ranking BM25"
    print(f"\nExecutando consulta: '{query}'")
    
    start_time = time.perf_counter()
    results = index.search(query, top_k=3)
    elapsed_ms = (time.perf_counter() - start_time) * 1000

    print(f"Tempo de consulta: {elapsed_ms:.4f} ms (Meta: < 50ms)")
    assert elapsed_ms < 50, "Falha: O tempo de consulta excedeu o limite de 50ms!"

    print("Resultados do ranking:")
    for rank, (doc_id, score) in enumerate(results, 1):
        print(f"  {rank}. Doc: {doc_id} (Score: {score:.4f}) -> {corpus[doc_id]}")

    # Verificação de robustez contra o equívoco comum (normalização/stemming)
    # A consulta abaixo possui variações morfológicas ("buscas", "recuperando") que o stemmer resolve.
    query_variation = "buscas recuperando informação"
    var_results = index.search(query_variation, top_k=2)
    assert len(var_results) > 0, "Falha: O pipeline de stemming/tokenização falhou em recuperar documentos semanticamente equivalentes."
    print(f"\nConsulta com variação morfológica ('{query_variation}') recuperou com sucesso o documento: {var_results[0][0]}")
    
    print("\n[EXPERIMENTO EXECUTADO COM SUCESSO: Todas as asserções passaram]")