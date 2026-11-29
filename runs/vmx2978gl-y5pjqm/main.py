import collections

# --- Estruturas de Dados ---
class TypeVar:
    def __init__(self, name):
        self.name = name
    def __repr__(self):
        return f"'{self.name}'"
    def __eq__(self, other):
        return isinstance(other, TypeVar) and self.name == other.name

class Type:
    def __init__(self, kind, value=None):
        self.kind = kind  # 'TVAR', 'INT', 'BOOL', 'ARROW', 'FORALL'
        self.value = value # TypeVar, int, bool, (Type, Type), [Type]
    
    def __repr__(self):
        if self.kind == 'TVAR': return str(self.value)
        if self.kind == 'INT': return "Int"
        if self.kind == 'BOOL': return "Bool"
        if self.kind == 'ARROW': return f"{self.value[0]} -> {self.value[1]}"
        if self.kind == 'FORALL': return f"forall {self.value[0]}. {self.value[1]}"
        return "UnknownType"

# --- Utilitários de Tipagem ---
def fresh_type_var():
    return TypeVar(f"t_{len(fresh_type_var.counter)}")
fresh_type_var.counter = 0

def substitute(t, sigma):
    # Implementação simplificada: aplica substituição recursivamente
    if t.kind == 'TVAR':
        return sigma.get(t.value) if t.value in sigma else t
    if t.kind == 'INT' or t.kind == 'BOOL':
        return t
    if t.kind == 'ARROW':
        t_in, t_out = t.value
        return Type(t.kind, (substitute(t_in, sigma), substitute(t_out, sigma)))
    if t.kind == 'FORALL':
        # Verifica se a variável quantificada está em sigma (não deve estar)
        if t.value[0].name in sigma:
             raise ValueError("Quantified variable cannot be substituted.")
        return Type(t.kind, (t.value[0], substitute(t.value[1], sigma)))
    return t

def unify(t1, t2):
    # Algoritmo de Robinson
    if t1.kind == 'TVAR':
        if t1.value in t2.value: # Ocorrência de tipo
            raise TypeError(f"Occurs check failed: {t1} in {t2}")
        return {t1.value: t2}
    if t2.kind == 'TVAR':
        if t2.value in t1.value: # Ocorrência de tipo
            raise TypeError(f"Occurs check failed: {t2} in {t1}")
        return {t2.value: t1}
    if t1.kind == 'INT' and t2.kind == 'INT': return {}
    if t1.kind == 'BOOL' and t2.kind == 'BOOL': return {}
    if t1.kind == 'ARROW' and t2.kind == 'ARROW':
        # Unifica domínios e codomínios
        s1 = unify(t1.value[0], t2.value[0])
        s2 = unify(t1.value[1], t2.value[1])
        return s1.copy() | s2
    
    raise TypeError(f"Type mismatch: {t1} and {t2}")

def compose_substitutions(s1, s2):
    # s2 . s1: aplica s1 primeiro, depois s2
    s_new = {}
    for k, v in s1.items():
        s_new[k] = substitute(v, s2)
    for k, v in s2.items():
        if k not in s_new:
            s_new[k] = v
    return s_new

# --- Algoritmo W ---
def algorithm_w(expression, gamma):
    # Gamma é um dicionário: VarName -> Type
    
    if expression['type'] == 'VAR':
        if expression['name'] not in gamma:
            raise NameError(f"Undefined variable: {expression['name']}")
        return gamma[expression['name']], {}

    elif expression['type'] == 'CONST_INT':
        return Type(kind='INT'), {}
    
    elif expression['type'] == 'LAMBDA':
        # Lambda x. E
        x_name = expression['param']
        body = expression['body']
        
        # 1. Gera novo tipo para x
        alpha = fresh_type_var()
        
        # 2. Novo ambiente: Gamma[x:alpha]
        gamma_new = gamma.copy()
        gamma_new[x_name] = alpha
        
        # 3. Chama W(body, gamma_new)
        tau_body, sigma_body = algorithm_w(body, gamma_new)
        
        # 4. Retorna (alpha -> tau_body, sigma_body)
        tau_result = Type(kind='ARROW', value=(alpha, tau_body))
        return tau_result, sigma_body

    elif expression['type'] == 'APPLICATION':
        # E1 E2
        e1, e2 = expression['func'], expression['arg']
        
        # 1. W(E1, Gamma) -> (tau1, sigma1)
        tau1, sigma1 = algorithm_w(e1, gamma)
        
        # 2. W(E2, sigma1(Gamma)) -> (tau2, sigma2)
        gamma_sigma1 = {k: substitute(v, sigma1) for k, v in gamma.items()}
        tau2, sigma2 = algorithm_w(e2, gamma_sigma1)
        
        # 3. Unificar sigma2(tau1) com tau2 -> beta
        tau1_sigma2 = substitute(tau1, sigma2)
        beta = fresh_type_var()
        tau_expected = Type(kind='ARROW', value=(tau1_sigma2, tau2))
        
        # Unificação: sigma2(tau1) ~ tau2 -> beta
        # O tipo esperado é tau1_sigma2 -> tau2. Unificamos com tau2 -> beta
        # Isso implica: tau1_sigma2 ~ tau2 e tau2 ~ beta.
        # Simplificando a regra de aplicação: Unificar tau1 com tau2 -> beta
        
        tau_expected_app = Type(kind='ARROW', value=(tau1_sigma2, tau2))
        
        # A regra correta é: Unificar tau1 com (tau2 -> beta)
        # Onde beta é um novo tipo.
        
        # Recalculando a unificação para aplicação:
        # Queremos tau1 = tau2 -> beta.
        # Unificamos tau1 com Type(kind='ARROW', value=(tau2, beta))
        
        # Gerar beta fresco para a unificação
        beta_app = fresh_type_var()
        tau_target = Type(kind='ARROW', value=(tau2, beta_app))
        
        # Unificar tau1 com tau_target
        sigma_unify = unify(tau1_sigma2, tau_target)
        
        # 4. Composição de substituições: sigma_final = sigma_unify . sigma2 . sigma1
        sigma_final = compose_substitutions(sigma_unify, compose_substitutions(sigma2, sigma1))
        
        # 5. Tipo resultante é beta_app
        tau_result = substitute(beta_app, sigma_final)
        return tau_result, sigma_final

    elif expression['type'] == 'LET':
        # let x = E1 in E2
        x_name = expression['var']
        e1, e2 = expression['val'], expression['body']
        
        # 1. W(E1, Gamma) -> (tau1, sigma1)
        tau1, sigma1 = algorithm_w(e1, gamma)
        
        # 2. Generalização: tau_gen = forall {free_vars(tau1) \ Gamma} . tau1
        free_vars = set()
        # Simplificação: assumimos que todos os TypeVars em tau1 que não estão em Gamma são livres
        for t in get_all_type_vars(tau1):
            if t.value not in gamma.values():
                free_vars.add(t.value)
        
        tau_gen = Type(kind='FORALL', value=(list(free_vars), tau1))
        
        # 3. Novo ambiente: Gamma' = sigma1(Gamma) [x:tau_gen]
        gamma_sigma1 = {k: substitute(v, sigma1) for k, v in gamma.items()}
        gamma_new = gamma_sigma1.copy()
        gamma_new[x_name] = tau_gen
        
        # 4. W(E2, Gamma_new) -> (tau2, sigma2)
        tau2, sigma2 = algorithm_w(e2, gamma_new)
        
        # 5. Retorna (tau2, sigma2 . sigma1)
        sigma_final = compose_substitutions(sigma2, sigma1)
        return tau2, sigma_final

# --- Funções Auxiliares de Debug/Teste ---
def get_all_type_vars(t):
    if t.kind == 'TVAR': return [t]
    if t.kind == 'ARROW': return get_all_type_vars(t.value[0]) + get_all_type_vars(t.value[1])
    if t.kind == 'FORALL': 
        vars_list = [Type(kind='TVAR', value=v) for v in t.value[0]]
        return vars_list + get_all_type_vars(t.value[1])
    return []

def run_test(expression, expected_type_repr):
    try:
        # Ambiente inicial vazio
        tau, sigma = algorithm_w(expression, {})
        
        # Aplica a substituição final ao tipo resultante
        final_tau = substitute(tau, sigma)
        
        print(f"✅ Sucesso. Tipo Inferido: {final_tau}")
        assert repr(final_tau) == expected_type_repr, f"Falha de tipo. Esperado: {expected_type_repr}, Obtido: {repr(final_tau)}"
        print("✅ Teste de tipo OK.")
    except (TypeError, NameError) as e:
        print(f"❌ Falha de Tipagem Esperada: {e}")
        # Para testes de erro, a lógica de assert deve ser ajustada, mas aqui focamos em inferência correta.
        assert "Falha de Tipagem Esperada" in str(e) or "Undefined variable" in str(e), "Erro inesperado durante a execução."
    except AssertionError as e:
        print(f"❌ Falha de Inferência: {e}")
    except Exception as e:
        print(f"❌ Erro Inesperado: {e}")

# --- Teste de Let-Polimorfismo (Identidade) ---
# id = \x. x
id_expr = {
    'type': 'LET',
    'var': 'id',
    'val': {
        'type': 'LAMBDA',
        'param': 'x',
        'body': {'type': 'VAR', 'name': 'x'}
    },
    'body': {'type': 'VAR', 'name': 'id'}
}

# Esperado: forall t. t -> t
expected_id_type = "forall ['t_0']. 't_0' -> 't_0'"
print("--- Teste 1: Let-Polimorfismo (Identidade) ---")
run_test(id_expr, expected_id_type)

# --- Teste de Ordem Superior (Composição) ---
# comp = \f. \x. f x
comp_expr = {
    'type': 'LET',
    'var': 'comp',
    'val': {
        'type': 'LAMBDA',
        'param': 'f',
        'body': {
            'type': 'LAMBDA',
            'param': 'x',
            'body': {'type': 'APPLICATION', 'func': {'type': 'VAR', 'name': 'f'}, 'arg': {'type': 'VAR', 'name': 'x'}}
        }
    },
    'body': {'type': 'VAR', 'name': 'comp'}
}

# Esperado: forall t1. (t1 -> t2) -> t1 -> t2
expected_comp_type = "forall ['t_0']. ('t_0' -> 't_1') -> 't_0' -> 't_1'"
print("\n--- Teste 2: Ordem Superior (Composição) ---")
run_test(comp_expr, expected_comp_type)