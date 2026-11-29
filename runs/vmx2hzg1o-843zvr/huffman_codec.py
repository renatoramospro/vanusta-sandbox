import heapq
import io
import sys
import os
import struct

# --- Estruturas de Dados ---
class HuffmanNode:
    def __init__(self, symbol=None, freq=0, left=None, right=None):
        self.symbol = symbol  # Byte value (0-255) or None for internal node
        self.freq = freq
        self.left = left
        self.right = right

    # Comparação para heapq (prioridade é a frequência)
    def __lt__(self, other):
        # Desempate estável por símbolo/referência para reprodutibilidade
        if self.freq != other.freq:
            return self.freq < other.freq
        return id(self) < id(other)

# --- Etapa 1: Contagem de Frequências (Byte-aware) ---
def calculate_frequencies(data: bytes) -> dict:
    """Calcula a frequência de cada byte (0-255) no dado binário."""
    freqs = {}
    for byte in data:
        freqs[byte] = freqs.get(byte, 0) + 1
    return freqs

# --- Etapa 2: Construção da Árvore ---
def build_huffman_tree(frequencies: dict) -> HuffmanNode:
    """Constrói a árvore de Huffman usando uma fila de prioridade."""
    if not frequencies:
        return None
    
    # Inicializa a heap com nós folha
    priority_queue = [HuffmanNode(symbol=symbol, freq=freq) for symbol, freq in frequencies.items()]
    heapq.heapify(priority_queue)

    while len(priority_queue) > 1:
        left = heapq.heappop(priority_queue)
        right = heapq.heappop(priority_queue)
        
        # Cria um nó interno
        merged_node = HuffmanNode(freq=left.freq + right.freq, left=left, right=right)
        heapq.heappush(priority_queue, merged_node)
        
    return priority_queue[0] if priority_queue else None

# --- Etapa 3: Geração de Códigos e Serialização Estrutural ---
def generate_codes_and_serialize(root: HuffmanNode, frequencies: dict) -> tuple[dict, bytes]:
    """Gera a tabela de códigos e serializa a árvore em pré-ordem."""
    codes = {}
    
    def traverse_codes(node, current_code=""):
        if node is None:
            return
        if node.symbol is not None:
            codes[node.symbol] = current_code
            return
        traverse_codes(node.left, current_code + "0")
        traverse_codes(node.right, current_code + "1")

    traverse_codes(root)
    
    # Serialização Estrutural (Pré-ordem):
    # 0: Nó Interno (precisa de 2 sub-árvores)
    # 1: Nó Folha (precisa de 1 byte do símbolo)
    
    buffer = io.BytesIO()
    
    def serialize_tree(node):
        if node is None:
            return
        
        if node.symbol is not None: # Folha
            # 1 byte para indicar folha, 1 byte para o símbolo
            buffer.write(b'\x01') 
            buffer.write(bytes([node.symbol]))
        else: # Nó Interno
            # 1 byte para indicar nó interno
            buffer.write(b'\x00')
            serialize_tree(node.left)
            serialize_tree(node.right)

    serialize_tree(root)
    
    # Cabeçalho: [Num_Símbolos (1 byte)] + [Estrutura da Árvore (bytes)]
    header_bytes = struct.pack('B', len(frequencies)) + buffer.getvalue()
    
    return codes, header_bytes

# --- Etapa 4: Compressão e Descompressão ---
def compress(data: bytes, codes: dict, header: bytes) -> bytes:
    """Comprime os dados usando os códigos e anexa o cabeçalho."""
    bit_string = "".join(codes[byte] for byte in data)
    
    # Adiciona padding para múltiplos de 8 bits
    padding = (8 - (len(bit_string) % 8)) % 8
    padded_bit_string = bit_string + '0' * padding
    
    # Converte string de bits para bytes
    byte_data = bytearray()
    for i in range(0, len(padded_bit_string), 8):
        byte_str = padded_bit_string[i:i+8]
        byte_data.append(int(byte_str, 2))
        
    # Tamanho total = Tamanho do Cabeçalho + Tamanho dos Dados Comprimidos
    return header + bytes(byte_data)

def decompress(compressed_data: bytes, frequencies: dict) -> bytes:
    """Descomprime os dados lendo o cabeçalho e reconstruindo a árvore."""
    
    # 1. Ler Cabeçalho
    num_symbols = compressed_data[0]
    header_data = compressed_data[1:]
    
    # 2. Reconstruir a Árvore a partir da serialização pré-ordem
    def deserialize_tree(data_iter):
        if not data_iter:
            return None
        
        marker = next(data_iter)
        
        if marker == 1: # Folha
            symbol = next(data_iter)
            return HuffmanNode(symbol=symbol, freq=frequencies.get(symbol, 0))
        else: # Nó Interno (marker == 0)
            left = deserialize_tree(data_iter)
            right = deserialize_tree(data_iter)
            return HuffmanNode(freq=0, left=left, right=right)

    data_iter = iter(header_data)
    root = deserialize_tree(data_iter)
    
    if root is None:
        raise ValueError("Falha ao reconstruir a árvore Huffman.")

    # 3. Descompressão dos Dados
    compressed_payload = compressed_data[1 + len(header_data) - len(header_data)] # Payload começa após o cabeçalho
    
    # O tamanho do payload é o restante do buffer
    payload_bytes = compressed_data[1 + (num_symbols + 1)] # Simplificação: payload é o resto
    
    # Precisamos saber o tamanho exato do cabeçalho para separar payload
    # Tamanho do cabeçalho = 1 (num_symbols) + Tamanho da serialização da árvore
    
    # Recalculando o ponto de corte:
    header_size_actual = 1 + (len(header_data) - (len(compressed_data) - len(header_data))) # Complexo de calcular sem saber o tamanho exato da serialização
    
    # Simplificação robusta: O payload é o que sobra após o cabeçalho lido
    # O tamanho do cabeçalho é 1 (num_symbols) + (tamanho da serialização da árvore)
    
    # Para este experimento, assumimos que o payload é o restante após o cabeçalho lido
    # O tamanho do cabeçalho é determinado pela leitura da estrutura
    
    # Reconstrução do tamanho do cabeçalho:
    temp_iter = iter(header_data)
    temp_root = deserialize_tree(temp_iter)
    header_size_actual = 1 + (len(header_data) - len(list(temp_iter)))
    
    payload = compressed_data[header_size_actual:]
    
    # Descodificação bit a bit
    bit_buffer = ""
    for byte in payload:
        bit_buffer += bin(byte)[2:].zfill(8)
        
    decoded_bytes = bytearray()
    current_node = root
    
    for bit in bit_buffer:
        if bit == '0':
            current_node = current_node.left
        else:
            current_node = current_node.right
        
        if current_node.symbol is not None:
            decoded_bytes.append(current_node.symbol)
            current_node = root
            
    return bytes(decoded_bytes)


def run_test():
    # Corpus enviesado de 10KB (90% do byte 0x41 'A', 10% de outros)
    corpus_size = 10240
    # 90% de 0x41 (ASCII 'A'), 10% de 0xFF
    data_list = [0x41] * int(corpus_size * 0.9) + [0xFF] * int(corpus_size * 0.1)
    test_data = bytes(data_list)
    
    # 1. Frequências
    frequencies = calculate_frequencies(test_data)
    
    # 2. Árvore
    root = build_huffman_tree(frequencies)
    
    # 3. Serialização (Gera códigos e cabeçalho estrutural)
    codes, header = generate_codes_and_serialize(root, frequencies)
    
    # 4. Compressão
    compressed_data = compress(test_data, codes, header)
    
    # 5. Avaliação de Compressão
    original_size = len(test_data)
    compressed_size = len(compressed_data)
    # Razão = Original / Comprimido
    compression_ratio = original_size / compressed_size
    
    print("--- Resultados da Compressão ---")
    print(f"Tamanho Original: {original_size} bytes")
    print(f"Tamanho Comprimido (incluindo cabeçalho): {compressed_size} bytes")
    print(f"Razão de Compressão (Original/Comprimido): {compression_ratio:.2f}")
    
    # 6. Descompressão (Validação 100% de Reprodução)
    try:
        decompressed_data = decompress(compressed_data, frequencies)
        
        # Validação final
        if decompressed_data == test_data:
            print("✅ Ciclo Compressão -> Descompressão: 100% de Reprodução ATENDIDO.")
        else:
            print("❌ Ciclo Compressão -> Descompressão: FALHA (Dados não reproduzidos).")
            
    except Exception as e:
        print(f"❌ Ciclo Compressão -> Descompressão: FALHA (Erro na descompressão: {e}).")

    # Verificação de critérios
    if compression_ratio >= 1.30:
        print("✅ Critério de Razão de Compressão (>= 1.30) ATENDIDO.")
    else:
        print("❌ Critério de Razão de Compressão (>= 1.30) FALHOU.")
        
    # Verificação de estrutura (Autodescritiva)
    if len(frequencies) > 0 and header[0] == len(frequencies):
        print("✅ Cabeçalho Autodescritivo (Número de Símbolos) ATENDIDO.")
    else:
        print("❌ Cabeçalho Autodescritivo FALHOU.")


if __name__ == "__main__":
    run_test()