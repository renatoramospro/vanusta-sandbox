# Simulação de um analisador estático que rastreia recursos
# Recurso: (ID, Linha_Abertura)
resource_tracker = {}
vazamentos_encontrados = []

def open_resource(resource_id, line_num):
    """Simula a chamada de abertura (e.g., open(), socket())."""
    resource_tracker[resource_id] = line_num
    print(f"DEBUG: Recurso {resource_id} aberto na linha {line_num}")

def close_resource(resource_id):
    """Simula a chamada de fechamento (e.g., close(), closesocket())."""
    if resource_id in resource_tracker:
        line_open = resource_tracker.pop(resource_id)
        print(f"DEBUG: Recurso {resource_id} fechado (aberto em {line_open})")
        return True
    return False

def analyze_code_snippet(snippet_type, resource_id, line_num):
    """
    Simula a execução do código e testa o conceito de escopo.
    snippet_type: 'Vazamento_Escopo' ou 'Fechamento_Correto'
    """
    print("\n--- Teste de Escopo ---")
    if snippet_type == 'Vazamento_Escopo':
        # Cenário: Recurso aberto, mas fechamento ocorre fora do escopo relevante
        open_resource(resource_id, line_num)
        # Simulação de bloco de escopo que termina sem fechar
        print("DEBUG: Escopo interno finalizado sem fechar.")
        # O fechamento nunca ocorre no escopo de abertura
        
        # Verificação após o escopo
        if resource_id in resource_tracker:
            vazamentos_encontrados.append(f"Vazamento em {resource_id} (Aberto em {line_num}) - Falha de Escopo")
        else:
            print("ERRO DE TESTE: Vazamento não detectado.")

    elif snippet_type == 'Fechamento_Correto':
        # Cenário: Recurso aberto e fechado dentro do escopo
        open_resource(resource_id, line_num)
        close_resource(resource_id)
        if resource_id in resource_tracker:
            print("ERRO DE TESTE: Recurso não foi limpo.")
        else:
            print("SUCESSO: Recurso aberto e fechado corretamente.")

# 1. Teste de Sucesso (Fechamento Correto)
analyze_code_snippet('Fechamento_Correto', 'R1', 10)

# 2. Ataque de Propósito (Contraexemplo: Falha por ignorar escopo)
# Se o analisador apenas contasse 'open' e 'close' globalmente, ele falharia aqui.
analyze_code_snippet('Vazamento_Escopo', 'R2', 20)

# 3. Resultado Final
print("\n=====================================")
if vazamentos_encontrados:
    print(f"✅ DETECÇÃO DE VAZAMENTO: {len(vazamentos_encontrados)} vazamentos encontrados.")
    for v in vazamentos_encontrados:
        print(f"   -> {v}")
else:
    print("❌ NENHUM VAZAMENTO DETECTADO (Esperado falha no teste de escopo).")
print("=====================================")