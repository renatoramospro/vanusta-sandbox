import json

class InventoryServer:
    def __init__(self):
        # Regras de negócio estritas definidas pelo servidor (Autoritativo)
        self.server_recipes = {
            "sword_epic": {
                "required_materials": {"iron": 10, "gem": 2},
                "craft_cost": 100,
                "allowed_stats": {"damage": 50, "durability": 100}
            }
        }
        self.player_gold = 50

    def craft_item(self, item_id, client_payload):
        """
        Valida e processa a criação de um item, impedindo manipulação de regras de negócio.
        """
        # 1. Validação de existência da receita oficial
        if item_id not in self.server_recipes:
            raise ValueError(f"Ataque detectado: Item '{item_id}' não existe nas regras do servidor.")
        
        recipe = self.server_recipes[item_id]

        # 2. ATAQUE COMUM: O cliente tenta enviar seu próprio custo ou modificadores para burlar as regras
        # A defesa correta IGNORA o payload do cliente para dados críticos e usa APENAS o servidor.
        enforced_cost = recipe["craft_cost"]
        enforced_stats = recipe["allowed_stats"]

        # Verificar se o cliente tentou injetar campos maliciosos ou custos adulterados
        if "craft_cost" in client_payload and client_payload["craft_cost"] != enforced_cost:
            raise SecurityError(f"Manipulação de regra detectada: Custo adulterado de {client_payload['craft_cost']} enviado (Esperado: {enforced_cost}).")

        if self.player_gold < enforced_cost:
            raise ValueError("Fundos insuficientes para o crafting.")

        # Deduz o ouro oficial e entrega o item com estatísticas oficiais
        self.player_gold -= enforced_cost
        return {
            "status": "success",
            "item": item_id,
            "stats": enforced_stats,
            "remaining_gold": self.player_gold
        }

class SecurityError(Exception):
    """Exceção disparada para violações de segurança e regras de negócio."""
    pass

# --- Testes Automatizados / Demonstração do Experimento ---
def run_tests():
    print("Iniciando testes de validação de regras de negócio...")
    server = InventoryServer()

    # Teste 1: Crafting legítimo (o jogador tem ouro suficiente e segue as regras)
    server.player_gold = 150 # Garante ouro suficiente
    try:
        result = server.craft_item("sword_epic", {"craft_cost": 100})
        print(f"[SUCESSO] Crafting legítimo realizado: {result}")
    except Exception as e:
        print(f"[FALHA] Crafting legítimo falhou indevidamente: {e}")
        exit(1)

    # Teste 2: Contraexemplo de Equívoco Comum - Tentativa de Injeção de Custo (Cliente tenta pagar 0)
    server.player_gold = 50 # Ouro insuficiente se a regra real for aplicada
    attack_payload_1 = {"craft_cost": 0, "stats": {"damage": 9999}}
    
    try:
        server.craft_item("sword_epic", attack_payload_1)
        print("[FALHA GRAVE] O servidor aceitou um custo adulterado!")
        exit(1)
    except SecurityError as se:
        print(f"[BLOQUEADO COM SUCESSO] Tentativa de manipulação de custo bloqueada: {se}")

    # Teste 3: Tentativa de criação de item inexistente (Injeção de ID)
    try:
        server.craft_item("admin_god_sword", {"craft_cost": 1})
        print("[FALHA GRAVE] O servidor permitiu criar um item não catalogado!")
        exit(1)
    except ValueError as ve:
        print(f"[BLOQUEADO COM SUCESSO] Tentativa de criação de item inválido bloqueada: {ve}")

    print("Todos os testes de segurança passaram com 100% de bloqueio de manipulações.")

if __name__ == "__main__":
    run_tests()