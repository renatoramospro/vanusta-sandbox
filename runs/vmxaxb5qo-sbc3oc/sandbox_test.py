import lua

# 1. Definir APIs seguras e perigosas
SAFE_APIS = {
    "game.log": lambda msg: print(f"[GAME LOG] {msg}"),
    "game.get_player_score": lambda: 100
}
DANGEROUS_APIS = ["os", "io"]

# 2. Criar o ambiente Lua restrito
lua_state = lua.LuaState()

# 3. Injetar apenas as APIs seguras no ambiente global do Lua
for name, func in SAFE_APIS.items():
    lua_state.globals()[name] = lua_state.new_userdata(lua.Type.FUNCTION, func)

# 4. Teste de Payload Seguro (Deve funcionar)
safe_script = "game.log('Script executado com sucesso no ambiente seguro'); print(game.get_player_score())"
print("--- Teste Seguro ---")
try:
    lua_state.execute(safe_script)
except Exception as e:
    print(f"ERRO INESPERADO NO TESTE SEGURO: {e}")

# 5. Teste de Payload Perigoso (Deve falhar/lançar exceção controlada)
# Tentativa de acessar 'os' (que não foi injetado)
dangerous_script = "os.execute('rm -rf /')"
print("\n--- Teste Perigoso (Acesso a 'os') ---")
try:
    lua_state.execute(dangerous_script)
    print("FALHA DE SEGURANÇA: Payload perigoso executado com sucesso.")
except lua.LuaError as e:
    # Esperamos que o LuaError ocorra porque 'os' não existe no ambiente restrito
    print(f"SUCESSO DE SEGURANÇA: Payload bloqueado. Exceção capturada: {e}")
except Exception as e:
    print(f"ERRO INESPERADO NO TESTE PERIGOSO: {e}")

# 6. Verificação final
print("\n--- Verificação Final ---")
# O critério de sucesso é atendido se o teste perigoso capturar um LuaError
# e o teste seguro rodar sem exceções.
if "SUCESSO DE SEGURANÇA" in locals().get('print', '') and "ERRO INESPERADO" not in locals().get('print', ''):
    print("CRITÉRIO DE SUCESSO ATENDIDO: 100% dos payloads perigosos falharam ao acessar APIs do SO.")
else:
    print("CRITÉRIO DE SUCESSO NÃO ATENDIDO.")