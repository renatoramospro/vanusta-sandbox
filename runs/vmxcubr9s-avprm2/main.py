def safe_buffer_write(buffer: list, data: list) -> bool:
    """
    Tenta escrever dados em um buffer, prevenindo buffer overflow.
    Retorna True se a escrita for completa, False se houver truncamento.
    """
    if not buffer:
        print("Erro: Buffer de destino vazio.")
        return False
    
    write_len = min(len(data), len(buffer))
    
    # Simulação de escrita segura (bounds checking implícito pelo min)
    for i in range(write_len):
        buffer[i] = data[i]
        
    if write_len < len(data):
        print(f"Aviso: Dados truncados. {len(data) - write_len} bytes não foram escritos.")
        return False
    
    print("Sucesso: Escrita completa e segura.")
    return True

# --- Teste 1: Escrita Segura (Sucesso) ---
buffer_ok = [0] * 5
data_ok = [1, 2, 3]
print("\n--- Teste 1: Escrita Segura ---")
safe_buffer_write(buffer_ok, data_ok)

# --- Teste 2: Ataque de Buffer Overflow (Prevenção) ---
buffer_overflow_target = [0] * 3
data_overflow = [1, 2, 3, 4, 5] # Tenta escrever 5 bytes em buffer de 3
print("\n--- Teste 2: Tentativa de Overflow (Prevenção) ---")
safe_buffer_write(buffer_overflow_target, data_overflow)

# --- Contraexemplo (Falha da versão incorreta) ---
# Se usássemos um array C-style ou ponteiro bruto sem bounds checking,
# a linha abaixo (se fosse C/C++) escreveria em memória adjacente,
# corrompendo o estado do sistema (crash ou comportamento indefinido).
# Em Python, a lista impõe o limite, mas o conceito de prevenção é o mesmo.
# Vamos simular o que aconteceria se ignorássemos o bounds check:
def unsafe_write_simulation(buffer: list, data: list):
    print("Simulando escrita insegura (ignora limites)...")
    for i in range(len(data)):
        # Se len(data) > len(buffer), isso causaria IndexError em Python,
        # mas em C/C++ seria um overflow de memória.
        buffer[i] = data[i]
    print("Simulação insegura concluída (em Python, falharia com IndexError).")

print("\n--- Contraexemplo: Versão Incorreta (Simulação de Falha) ---")
try:
    unsafe_write_simulation(buffer_overflow_target, data_overflow)
except IndexError as e:
    print(f"Resultado Observável do Contraexemplo: Capturado IndexError ({e}). A segurança do Rust (e do Python) previne o acesso fora dos limites.")
