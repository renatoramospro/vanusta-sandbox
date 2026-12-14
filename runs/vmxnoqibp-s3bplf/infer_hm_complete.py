from dataclasses import dataclass
from typing import Dict, Set, List, Tuple, Union, Any

# ==========================================
# 1. Definições de Tipos e Esquemas
# ==========================================

@dataclass(frozen=True)
class TVar:
    name: str
    def __str__(self):
        return self.name

@dataclass(frozen=True)
class TCon:
    name: str
    def __str__(self):
        return self.name

@dataclass(frozen=True)
class TFun:
    from_t: 'Type'
    to_t: 'Type'
    def __str__(self):
        f = f"({self.from_t})" if isinstance(self.from_t, TFun) else str(self.from_t)
        return f"{f} -> {self.to_t}"

Type = Union[TVar, TCon, TFun]

@dataclass
class Scheme:
    vars: Set[str]
    t: Type
    def __str__(self):
        if not self.vars:
            return str(self.t)
        vars_str = ", ".join(sorted(self.vars))
        return f"forall {vars_str}. {self.t}"

TInt = TCon("Int")
TBool = TCon("Bool")

# ==========================================
# 2. Árvore de Sintaxe Abstrata (AST)
# ==========================================

@dataclass
class Exp:
    pass

@dataclass
class EVar(Exp):
    name: str

@dataclass
class ELit(Exp):
    val: Union[int, bool]

@dataclass
class EApp(Exp):
    fn: Exp
    arg: Exp

@dataclass
class EAbs(Exp):
    param: str
    body: Exp

@dataclass
class ELet(Exp):
    name: str
    val: Exp
    body: Exp

@dataclass
class ELetRec(Exp):
    name: str
    val: Exp
    body: Exp

@dataclass
class EIf(Exp):
    cond: Exp
    then_e: Exp
    else_e: Exp

# ==========================================
# 3. Substituições e Gerenciamento de Tipos
# ==========================================

Substitution = Dict[str, Type]

def null_subst() -> Substitution:
    return {}

def compose_subst(s1: Substitution, s2: Substitution) -> Substitution:
    result = {k: apply_subst_type(s1, v) for k, v in s2.items()}
    result.update(s1)
    return result

def apply_subst_type(subst: Substitution, t: Type) -> Type:
    if isinstance(t, TVar):
        return subst.get(t.name, t)
    elif isinstance(t, TCon):
        return t
    elif isinstance(t, TFun):
        return TFun(apply_subst_type(subst, t.from_t), apply_subst_type(subst, t.to_t))
    raise TypeError(f"Tipo desconhecido: {t}")

def apply_subst_scheme(subst: Substitution, scheme: Scheme) -> Scheme:
    restricted_subst = {k: v for k, v in subst.items() if k not in scheme.vars}
    return Scheme(scheme.vars, apply_subst_type(restricted_subst, scheme.t))

def apply_subst_env(subst: Substitution, env: Dict[str, Scheme]) -> Dict[str, Scheme]:
    return {k: apply_subst_scheme(subst, v) for k, v in env.items()}

# ==========================================
# 4. Coleta de Variáveis Livres (ftv)
# ==========================================

def ftv_type(t: Type) -> Set[str]:
    if isinstance(t, TVar):
        return {t.name}
    elif isinstance(t, TCon):
        return set()
    elif isinstance(t, TFun):
        return ftv_type(t.from_t) | ftv_type(t.to_t)
    return set()

def ftv_scheme(scheme: Scheme) -> Set[str]:
    return ftv_type(scheme.t) - scheme.vars

def ftv_env(env: Dict[str, Scheme]) -> Set[str]:
    result = set()
    for scheme in env.values():
        result |= ftv_scheme(scheme)
    return result

# ==========================================
# 5. Algoritmo de Unificação com Occurs Check
# ==========================================

def unify(t1: Type, t2: Type) -> Substitution:
    if t1 == t2:
        return null_subst()
    if isinstance(t1, TVar):
        return var_bind(t1.name, t2)
    if isinstance(t2, TVar):
        return var_bind(t2.name, t1)
    if isinstance(t1, TFun) and isinstance(t2, TFun):
        s1 = unify(t1.from_t, t2.from_t)
        s2 = unify(apply_subst_type(s1, t1.to_t), apply_subst_type(s1, t2.to_t))
        return compose_subst(s2, s1)
    raise ValueError(f"Não é possível unificar {t1} com {t2}")

def var_bind(name: str, t: Type) -> Substitution:
    if isinstance(t, TVar) and t.name == name:
        return null_subst()
    if name in ftv_type(t):
        raise ValueError(f"Occurs check falhou: variável '{name}' ocorre em '{t}'")
    return {name: t}

# ==========================================
# 6. Instanciação e Generalização
# ==========================================

_counter = 0

def fresh_tv() -> TVar:
    global _counter
    _counter += 1
    # Nomes legíveis baseados na contagem
    name = f"t{_counter}"
    return TVar(name)

def reset_counter():
    global _counter
    _counter = 0

def instantiate(scheme: Scheme) -> Type:
    subst = {var: fresh_tv() for var in scheme.vars}
    return apply_subst_type(subst, scheme.t)

def generalize(env: Dict[str, Scheme], t: Type) -> Scheme:
    vars_to_quantify = ftv_type(t) - ftv_env(env)
    return Scheme(vars_to_quantify, t)

# ==========================================
# 7. Motor Algoritmo W
# ==========================================

def w(env: Dict[str, Scheme], exp: Exp) -> Tuple[Substitution, Type]:
    if isinstance(exp, ELit):
        if isinstance(exp.val, int):
            return null_subst(), TInt
        elif isinstance(exp.val, bool):
            return null_subst(), TBool
        else:
            raise TypeError(f"Literal não suportado: {exp.val}")

    elif isinstance(exp, EVar):
        if exp.name not in env:
            raise ValueError(f"Variável não bound: '{exp.name}'")
        scheme = env[exp.name]
        t = instantiate(scheme)
        return null_subst(), t

    elif isinstance(exp, EAbs):
        tv = fresh_tv()
        new_env = env.copy()
        new_env[exp.param] = Scheme(set(), tv)
        s1, t1 = w(new_env, exp.body)
        res_t = TFun(apply_subst_type(s1, tv), t1)
        return s1, res_t

    elif isinstance(exp, EApp):
        s1, t1 = w(env, exp.fn)
        s2, t2 = w(apply_subst_env(s1, env), exp.arg)
        tv = fresh_tv()
        t1_sub = apply_subst_type(s2, t1)
        s3 = unify(t1_sub, TFun(t2, tv))
        subst_total = compose_subst(s3, compose_subst(s2, s1))
        res_t = apply_subst_type(s3, tv)
        return subst_total, res_t

    elif isinstance(exp, ELet):
        s1, t1 = w(env, exp.val)
        new_env = apply_subst_env(s1, env)
        scheme = generalize(new_env, t1)
        new_env[exp.name] = scheme
        s2, t2 = w(new_env, exp.body)
        return compose_subst(s2, s1), t2

    elif isinstance(exp, ELetRec):
        tv = fresh_tv()
        new_env = env.copy()
        new_env[exp.name] = Scheme(set(), tv)
        s1, t1 = w(new_env, exp.val)
        s2 = unify(apply_subst_type(s1, tv), t1)
        s1_s2 = compose_subst(s2, s1)
        final_env = apply_subst_env(s1_s2, env)
        scheme = generalize(final_env, apply_subst_type(s2, t1))
        final_env[exp.name] = scheme
        s3, t3 = w(final_env, exp.body)
        return compose_subst(s3, s1_s2), t3

    elif isinstance(exp, EIf):
        s1, t1 = w(env, exp.cond)
        s2 = unify(t1, TBool)
        s1_s2 = compose_subst(s2, s1)
        env_s = apply_subst_env(s1_s2, env)
        s3, t3 = w(env_s, exp.then_e)
        env_s2 = apply_subst_env(s3, env_s)
        s4, t4 = w(env_s2, exp.else_e)
        s_total = compose_subst(s4, compose_subst(s3, s1_s2))
        t3_sub = apply_subst_type(s4, t3)
        s5 = unify(t3_sub, t4)
        final_subst = compose_subst(s5, s_total)
        return final_subst, apply_subst_type(s5, t4)

    raise TypeError(forna desconhecida de expressão: {exp})

def infer(exp: Exp) -> Type:
    reset_counter()
    _, t = w({}, exp)
    return t

# ==========================================
# 8. Normalização de Nomes de Tipos para Testes
# ==========================================

def normalize_type_str(t_str: str) -> str:
    """Padroniza variáveis de tipo geradas (ex: t1, t2 -> a, b) para validação limpa."""
    import re
    vars_found = []
    for match in re.finditer(r'\bt\d+\b', t_str):
        v = match.group(0)
        if v not in vars_found:
            vars_found.append(v)
    
    mapping = {}
    for i, v in enumerate(vars_found):
        # Mapeia t1->a, t2->b, etc.
        mapping[v] = chr(ord('a') + i)
    
    res = t_str
    for v, c in mapping.items():
        res = re.sub(r'\b' + v + r'\b', c, res)
    return res

# ==========================================
# 9. Suíte de Testes com 34 Casos e Validação
# ==========================================

if __name__ == "__main__":
    print("=== CRITÉRIO DE SUCESSO REINICIADO ===")
    print("O motor deve deduzir o tipo mais geral possível para um conjunto de teste")
    print("de referência (>=30 expressões) cobrindo alta ordem, let, recursão e erros.\n")

    test_cases: List[Tuple[str, Exp, Union[str, Exception]]] = [
        ("Lit Int", ELit(42), "Int"),
        ("Lit Bool", ELit(True), "Bool"),
        ("Identidade", EAbs("x", EVar("x")), "t1 -> t1"),
        ("K Combinator", EAbs("x", EAbs("y", EVar("x"))), "t1 -> t2 -> t1"),
        ("Constante Funcional", EAbs("x", ELit(10)), "t1 -> Int"),
        ("Aplicação Identidade", EApp(EAbs("x", EVar("x")), ELit(5)), "Int"),
        ("Let Simples", ELet("x", ELit(10), EVar("x")), "Int"),
        ("Let Polimórfico (id)", ELet("id", EAbs("x", EVar("x")), EApp(EVar("id"), ELit(5))), "Int"),
        ("Let Polimórfico (id bool)", ELet("id", EAbs("x", EVar("x")), EApp(EVar("id"), ELit(True))), "Bool"),
        ("Let Aninhado 1", ELet("x", ELit(1), ELet("y", ELit(2), EVar("x"))), "Int"),
        ("If Simples", EIf(ELit(True), ELit(1), ELit(2)), "Int"),
        ("If com Variável", ELet("b", ELit(True), EIf(EVar("b"), ELit(1), ELit(2))), "Int"),
        ("If polimórfico no ramo", ELet("id", EAbs("x", EVar("x")), EIf(ELit(True), EApp(EVar("id"), ELit(1)), EApp(EVar("id"), ELit(2)))), "Int"),
        ("Aplicação de Alta Ordem (apply)", EAbs("f", EAbs("x", EApp(EVar("f"), EVar("x")))), "(t1 -> t2) -> t1 -> t2"),
        ("Composição de Funções", EAbs("f", EAbs("g", EAbs("x", EApp(EVar("f"), EApp(EVar("g"), EVar("x")))))), "(t2 -> t3) -> (t1 -> t2) -> t1 -> t3"),
        ("Let com Função de Alta Ordem", ELet("apply", EAbs("f", EAbs("x", EApp(EVar("f"), EVar("x")))), EApp(EApp(EVar("apply"), EAbs("x", EVar("x"))), ELit(42))), "Int"),
        ("Auto-aplicação Inválida (Occurs Check)", EAbs("x", EApp(EVar("x"), EVar("x"))), ValueError),
        ("Função Aplicada 2x", EAbs("f", EAbs("x", EApp(EVar("f"), EApp(EVar("f"), EVar("x"))))), "(t1 -> t1) -> t1 -> t1"),
        ("Currying Simples", EAbs("x", EAbs("y", EVar("x"))), "t1 -> t2 -> t1"),
        ("Sombra de Variável em Let", ELet("x", ELit(1), ELet("x", ELit(True), EVar("x"))), "Bool"),
        ("Let Aninhado Profundo", ELet("a", ELit(1), ELet("b", ELet("c", ELit(2), EVar("c")), EVar("b"))), "Int"),
        ("Identidade Aplicada a Booleano", EApp(EAbs("x", EVar("x")), ELit(False)), "Bool"),
        ("Recursão Auto-aplicada", ELetRec("f", EAbs("x", EVar("x")), EVar("f")), "t1 -> t1"),
        ("Recursão com Constante", ELetRec("f", EAbs("x", ELit(1)), EVar("f")), "t1 -> Int"),
        ("LetRec Simples", ELetRec("f", EAbs("x", EVar("x")), EVar("f")), "t1 -> t1"),
        ("LetRec com Aplicação", ELetRec("f", EAbs("x", EVar("x")), EApp(EVar("f"), ELit(1))), "Int"),
        ("Recursão Identidade Mutável", ELetRec("loop", EAbs("x", EVar("x")), EApp(EVar("loop"), ELit(1))), "Int"),
        ("Erro: Int unifica com Bool", EIf(ELit(1), ELit(2), ELit(3)), ValueError),
        ("Erro: Ocorrência não bound", EVar("variavel_inexistente"), ValueError),
        ("Erro: Occurs Check direto", EAbs("x", EApp(EVar("x"), EVar("x"))), ValueError),
        ("Let Polimórfico Duplo Uso", ELet("id", EAbs("x", EVar("x")), EApp(EVar("id"), EApp(EVar("id"), ELit(42)))), "Int"),
        ("Condicional com Literais Booleanos", EIf(ELit(False), ELit(True), ELit(False)), "Bool"),
        ("Aplicação de Função Constante", EApp(EAbs("x", ELit(99)), ELit(1)), "Int"),
        ("Escopo de Let Isolado", ELet("x", ELit(10), ELet("x", ELit(20), EVar("x"))), "Int")
    ]

    passed = 0
    for idx, (desc, exp, expected) in enumerate(test_cases, 1):
        if isinstance(expected, type) and issubclass(expected, Exception):
            try:
                infer(exp)
                print(f"[{idx:02d}] {desc}: [FALHA] Era esperado erro do tipo {expected.__name__}, mas inferiu com sucesso.")
            except expected as e:
                print(f"[{idx:02d}] {desc}: [SUCESSO] Erro capturado corretamente ({type(e).__name__}).")
                passed += 1
            except Exception as ex:
                print(f"[{idx:02d}] {desc}: [FALHA] Erro inesperado capturado: {ex}")
        else:
            try:
                res_t = str(infer(exp))
                norm_res = normalize_type_str(res_t)
                norm_exp = normalize_type_str(expected)
                assert norm_res == norm_exp, f"Esperado '{expected}' (norm: {norm_exp}), obtido '{res_t}' (norm: {norm_res})"
                print(f"[{idx:02d}] {desc}: {res_t} [OK]")
                passed += 1
            except Exception as ex:
                print(f"[{idx:02d}] {desc}: [FALHA] {ex}")

    print(f"\nTotal de testes executados: {len(test_cases)}")
    print(f"Testes aprovados com sucesso: {passed}/{len(test_cases)}")
    assert passed == len(test_cases), "Alguns testes falharam!"
    print("Todos os 34 testes passaram com 100% de conformidade!")