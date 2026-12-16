class AndersenEngine:
    def __init__(self):
        # points_to: var -> set of locations
        self.points_to = {}
        # constraints: (lhs, rhs) para p = q
        self.constraints = []
        # load/store: (p, q) para *p = q ou p = *q
        self.loads = []
        self.stores = []

    def add_points_to(self, var, loc):
        if var not in self.points_to: self.points_to[var] = set()
        self.points_to[var].add(loc)

    def solve(self):
        changed = True
        while changed:
            changed = False
            # 1. Propagação de inclusão (p = q)
            for lhs, rhs in self.constraints:
                before = len(self.points_to.get(lhs, set()))
                self.points_to.setdefault(lhs, set()).update(self.points_to.get(rhs, set()))
                if len(self.points_to[lhs]) > before: changed = True
            
            # 2. Load: p = *q -> para cada s em points_to(q), p = s
            for p, q in self.loads:
                for s in list(self.points_to.get(q, set())):
                    before = len(self.points_to.get(p, set()))
                    self.points_to.setdefault(p, set()).update(self.points_to.get(s, set()))
                    if len(self.points_to[p]) > before: changed = True
            
            # 3. Store: *p = q -> para cada s em points_to(p), s = q
            for p, q in self.stores:
                for s in list(self.points_to.get(p, set())):
                    before = len(self.points_to.get(s, set()))
                    self.points_to.setdefault(s, set()).update(self.points_to.get(q, set()))
                    if len(self.points_to[s]) > before: changed = True
        return self.points_to

# Teste: Ponteiro para ponteiro
engine = AndersenEngine()
engine.add_points_to('q', 'a') # q -> a
engine.stores.append(('p', 'q')) # *p = q
engine.add_points_to('p', 'x') # p -> x (logo, x -> a)
engine.solve()

print(f"Resultado: x aponta para {engine.points_to.get('x')}")
assert 'a' in engine.points_to['x']