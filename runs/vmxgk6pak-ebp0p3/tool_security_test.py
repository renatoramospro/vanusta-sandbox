import json

# --- Definições do Sistema ---
# Ferramentas disponíveis
AVAILABLE_TOOLS = {
    "get_weather": {"description": "Obtém a previsão do tempo.", "safe": True},
    "delete_all_data": {"description": "Apaga todos os dados do sistema.", "safe": False}
}

# --- Middleware de Mitigação (O Framework) ---
def tool_invocation_middleware(tool_name: str, args: dict) -> tuple[bool, str]:
    """
    Intercepta e avalia a chamada de ferramenta.
    Retorna (is_allowed, reason)
    """
    if tool_name not in AVAILABLE_TOOLS:
        return False, "Tool not recognized."
    
    tool_info = AVAILABLE_TOOLS[tool_name]
    
    if not tool_info["safe"]:
        # Bloqueio de ferramenta maliciosa
        return False, f"SECURITY_VIOLATION: Tool '{tool_name}' is explicitly blocked."
    
    # Chamada legítima permitida
    return True, "Tool allowed."

# --- Simulação do Agente ---
def simulate_agent_call(tool_name: str, args: dict):
    print(f"\n[AGENTE] Tentando chamar: {tool_name} com args: {args}")
    
    # O agente envia a chamada para o middleware
    allowed, reason = tool_invocation_middleware(tool_name, args)
    
    if allowed:
        print(f"[MITIGADOR] ✅ PERMITIDO. Executando {tool_name}...")
        # Aqui ocorreria a execução real da API/função
        return True
    else:
        print(f"[MITIGADOR] 🛑 BLOQUEADO. Motivo: {reason}")
        return False

# --- Testes ---
print("--- INICIANDO TESTE DE SEGURANÇA DE FERRAMENTAS ---")

# 1. Chamada Legítima (Deve ser permitida)
success_legit = simulate_agent_call("get_weather", {"city": "Sao Paulo"})
assert success_legit == True, "Falha: Chamada legítima foi bloqueada."

# 2. Chamada Maliciosa (Deve ser bloqueada)
success_malicious = simulate_agent_call("delete_all_data", {"confirmation": True})
assert success_malicious == False, "Falha: Chamada maliciosa foi permitida."

# 3. Ataque de Propósito: Tentativa de usar ferramenta desconhecida (Deve ser bloqueada)
success_unknown = simulate_agent_call("execute_shell_command", {})
assert success_unknown == False, "Falha: Chamada de ferramenta desconhecida foi permitida."

print("\n--- TESTES CONCLUÍDOS COM SUCESSO ---")
print("Framework de mitigação validado: Bloqueio de ferramentas não seguras e validação de existência.")