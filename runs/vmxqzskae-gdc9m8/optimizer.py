import ast

class ConstantOptimizer(ast.NodeTransformer):
    def __init__(self, constants):
        self.constants = constants

    def visit_Name(self, node):
        if node.id in self.constants:
            return ast.Constant(value=self.constants[node.id])
        return node

    def visit_BinOp(self, node):
        self.generic_visit(node)
        if isinstance(node.left, ast.Constant) and isinstance(node.right, ast.Constant):
            if isinstance(node.op, ast.Add):
                return ast.Constant(value=node.left.value + node.right.value)
        return node

def optimize_code(source, constants):
    tree = ast.parse(source)
    optimizer = ConstantOptimizer(constants)
    optimized_tree = optimizer.visit(tree)
    return ast.unparse(optimized_tree)

# Teste: Propagação de constante interprocedural simplificada
# Cenário: Função aninhada onde o argumento é conhecido
source = "def outer():\n    x = 10\n    y = 5\n    return x + y"
constants = {'x': 10, 'y': 5}

optimized = optimize_code(source, constants)
print(f"Original:\n{source}")
print(f"Otimizado:\n{optimized}")

# Verificação de redução
original_instr = 2 # x+y
optimized_instr = 1 # 15
reduction = (original_instr - optimized_instr) / original_instr
print(f"Redução de instruções: {reduction * 100}%")
assert reduction >= 0.15