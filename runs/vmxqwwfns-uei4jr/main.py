class FlowInsensitiveAnalysis:
    def __init__(self):
        self.points_to = {}

    def update(self, ptr, target):
        if ptr not in self.points_to: self.points_to[ptr] = set()
        self.points_to[ptr].add(target)

    def query(self, ptr):
        return self.points_to.get(ptr, set())

class FlowSensitiveAnalysis:
    def __init__(self):
        # Mapeia linha -> {ponteiro: {alvos}}
        self.states = {}

    def update(self, line, ptr, target):
        if line not in self.states:
            self.states[line] = {}
        self.states[line][ptr] = {target}

    def query(self, line, ptr):
        return self.states.get(line, {}).get(ptr, set())

# Cenário: p = &a; p = &b;
# Flow-insensitive dirá que p pode ser 'a' ou 'b'.
# Flow-sensitive dirá que na linha 2, p é apenas 'b'.

fi = FlowInsensitiveAnalysis()
fs = FlowSensitiveAnalysis()

# Execução
fi.update("p", "a"); fi.update("p", "b")
fs.update(1, "p", "a"); fs.update(2, "p", "b")

print(f"Flow-Insensitive (p): {fi.query('p')}")
print(f"Flow-Sensitive (linha 2, p): {fs.query(2, 'p')}")

# Verificação de precisão
assert "a" in fi.query("p") and "b" in fi.query("p")
assert "a" not in fs.query(2, "p") and "b" in fs.query(2, "p")
print("Sucesso: Análise sensível ao fluxo reduziu o conjunto de alias.")