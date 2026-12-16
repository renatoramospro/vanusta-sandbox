import sys

# ---------------------------------------------------------
# 1. Definição do Modelo de Classes e IR (Intermediate Representation)
# ---------------------------------------------------------
class ClassNode:
    def __init__(self, name, parent=None):
        self.name = name
        self.parent = parent
        self.methods = {} # nome_metodo -> corpo/implementacao
        self.subclasses = []
        if parent:
            parent.subclasses.append(self)

class CallInstruction:
    def __init__(self, receiver_var, receiver_static_type, method_name, args):
        self.receiver_var = receiver_var
        self.receiver_static_type = receiver_static_type
        self.method_name = method_name
        self.args = args
        self.is_virtual = True # Inicialmente todas as chamadas de método são virtuais
        self.resolved_target = None

# ---------------------------------------------------------
# 2. Motor de Class Hierarchy Analysis (CHA) e Desvirtualização
# ---------------------------------------------------------
class CHADevirtualizer:
    def __init__(self):
        self.classes = {}
        self.dynamic_classes_loaded = False

    def register_class(self, node: ClassNode):
        self.classes[node.name] = node

    def get_all_subclasses(self, node: ClassNode):
        result = [node]
        for sub in node.subclasses:
            result.extend(self.get_all_subclasses(sub))
        return result

    def resolve_method_implementations(self, static_type_name: str, method_name: str):
        """
        Retorna o conjunto de todas as implementações possíveis de um método
        considerando a classe estática e todas as suas subclasses (CHA).
        """
        if static_type_name not in self.classes:
            return set()
        
        root_class = self.classes[static_type_name]
        subclasses = self.get_all_subclasses(root_class)
        
        implementations = set()
        for cls in subclasses:
            # Sobe na hierarquia da classe para encontrar a implementacao efetiva
            curr = cls
            found = None
            while curr:
                if method_name in curr.methods:
                    found = (curr.name, curr.methods[method_name])
                    break
                curr = curr.parent
            if found:
                implementations.add(found)
        return implementations

    def optimize_method_calls(self, instructions):
        optimized_instructions = []
        indirect_calls_before = 0
        indirect_calls_after = 0

        for instr in instructions:
            if isinstance(instr, CallInstruction):
                if instr.is_virtual:
                    indirect_calls_before += 1
                    
                    # Se houver carregamento dinâmico ativo e a hierarquia não for fechada,
                    # o CHA deve ser conservador e NÃO desvirtualizar sem guarda.
                    if self.dynamic_classes_loaded:
                        # Modo conservador: mantemos virtual por segurança
                        optimized_instructions.append(instr)
                        indirect_calls_after += 1
                        continue

                    # Executa CHA
                    possible_impls = self.resolve_method_implementations(
                        instr.receiver_static_type, instr.method_name
                    )

                    # Critério Monomórfico do CHA: exatamente 1 implementação possível
                    if len(possible_impls) == 1:
                        target_class, target_func = list(possible_impls)[0]
                        # Converte em chamada estática/direta
                        instr.is_virtual = False
                        instr.resolved_target = (target_class, target_func)
                        # Como foi desvirtualizada, deixa de ser indireta no despacho
                    else:
                        indirect_calls_after += 1
            
            optimized_instructions.append(instr)

        return optimized_instructions, indirect_calls_before, indirect_calls_after

# ---------------------------------------------------------
# 3. Conjunto de Testes Polimórficos e Validação Semântica
# ---------------------------------------------------------
def run_simulation():
    print("=== INICIALIZANDO MOTOR CHA ===")
    
    # Construindo Hierarquia:
    # Animal (fala)
    #   ├── Cachorro (fala -> "Au Au")
    #   └── Gato (fala -> "Miau") [Gato é carregado estaticamente no início]
    
    ch = CHADevirtualizer()
    animal = ClassNode("Animal")
    animal.methods["fala"] = lambda: "Som genérico"
    
    cachorro = ClassNode("Animal", parent=animal)
    cachorro.name = "Cachorro"
    cachorro.methods["fala"] = lambda: "Au Au"
    
    gato = ClassNode("Animal", parent=animal)
    gato.name = "Gato"
    gato.methods["fala"] = lambda: "Miau"

    ch.register_class(animal)
    ch.register_class(cachorro)
    ch.register_class(gato)

    # Cenário de Teste 1: Apenas Cachorro existe na hierarquia para um dado tipo estático restrito,
    # ou testando múltiplos locais de chamada.
    # Vamos criar uma classe onde o tipo estático é 'Cachorro' (sem subclasses).
    poodle = ClassNode("Cachorro", parent=cachorro)
    poodle.name = "Poodle"
    poodle.methods["fala"] = lambda: "Yip Yip"
    ch.register_class(poodle)

    # Se chamamos num receptor cujo tipo estático é 'Poodle', só existe 'Poodle'.
    # Se chamamos num receptor cujo tipo estático é 'Animal', existem Cachorro, Gato, Poodle (polimórfico).
    
    instructions = [
        CallInstruction("obj1", "Poodle", "fala", []),     # Monomórfico via CHA -> deve desvirtualizar
        CallInstruction("obj2", "Cachorro", "fala", []),  # Possui Poodle como subclasse -> Polimórfico (2 impls)
        CallInstruction("obj3", "Animal", "fala", []),    # Possui Cachorro, Gato, Poodle -> Polimórfico (>1 impl)
    ]

    print(f"\nTotal de instruções de chamada: {len(instructions)}")
    
    # Executando otimização CHA
    opt_instruções, antes, depois = ch.optimize_method_calls(instructions)
    
    print(f"Chamadas indiretas ANTES: {antes}")
    print(f"Chamadas indiretas DEPOIS: {depois}")
    reduction = ((antes - depois) / antes) * 100 if antes > 0 else 0
    print(f"Redução de chamadas indiretas: {reduction:.2f}%")

    assert reduction >= 30, f"Falha no critério de sucesso: redução de {reduction}% é menor que 30%."

    # Testando tratamento de carregamento dinâmico (Conservatismo)
    print("\n=== SIMULANDO CARREGAMENTO DINÂMICO DE CLASSES ===")
    ch.dynamic_classes_loaded = True
    
    # Resetando instruções para teste conservador
    instructions_dynamic = [
        CallInstruction("obj1", "Poodle", "fala", []),
    ]
    _, antes_dyn, depois_dyn = ch.optimize_method_calls(instructions_dynamic)
    print(f"Com carregamento dinâmico - Indiretas antes: {antes_dyn}, depois: {depois_dyn}")
    assert depois_dyn == antes_dyn, "Erro: O motor não deve desvirtualizar de forma otimista quando há classes carregadas dinamicamente sem salvaguardas."

    print("\n[SUCESSO] Todos os testes do motor CHA passaram com êxito!")

if __name__ == "__main__":
    run_simulation()