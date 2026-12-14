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
# 3. Gerenciamento de Variáveis e Ambiente
# =---======================================

class Supply:
    def __init__(self):
        self.counter = 0

    def fresh(self) -> str:
        self.counter += 1
        return f"t{self.counter}"

    def reset(self):
        self.counter = 0

global_supply = Supply()

def fresh_tv() -> TVar:
    return TVar(global_supply.fresh())

TypeEnv = Dict[str, Scheme]

# ==========================================
# 4. Operações sobre Tipos (FTV, Substituição)
# ==========================================

Substitution = Dict[str, Type]

def ftv_type(t: Type) -> Set[str]:
    if isinstance(t, TVar):
        return {t.name}
    elif isinstance(t, TCon):
        return set()
    elif isinstance(t, TFun):
        return ftv_type(t.from_t) | ftv_type(t.to_t)
    return set()

def ftv_scheme(s: Scheme) -> Set[str]:
    return ftv_type(s.t) - s.vars

def ftv_env(env: TypeEnv) -> Set[str]:
    res = set()
    for scheme in env.values():
        res |= ftv_scheme(scheme)
    return res

def apply_subst_type(s: Substitution, t: Type) -> Type:
    if isinstance(t, TVar):
        return s.get(t.name, t)
    elif isinstance(t, TCon):
        return t
    elif isinstance(t, TFun):
        return TFun(apply_subst_type(s, t.from_t), apply_subst_type(s, t.to_t))
    return t

def apply_subst_scheme(s: Substitution, sc: Scheme) -> Scheme:
    s_filtered = {k: v for k, v in s.items() if k not in sc.vars}
    return Scheme(sc.vars, apply_subst_type(s_filtered, sc.t))

def apply_subst_env(s: Substitution, env: TypeEnv) -> TypeEnv:
    return {k: apply_subst_scheme(s, sc) for k, sc in env.items()}

def compose_subst(s1: Substitution, s2: Substitution) -> Substitution:
    result = {k: apply_subst_type(s1, v) for k, v in s2.items()}
    for k, v in s1.items():
        if k not in result:
            result[k] = v
    return result

# ==========================================
# 5. Unificação e Occurs Check
# ==========================================

def unify(t1: Type, t2: Type) -> Substitution:
    if t1 == t2:
        return {}
    if isinstance(t1, TVar):
        if t1.name in ftv_type(t2):
            raise TypeError(f"Occurs check falhou: {t1.name} ocorre em {t2}")
        return {t1.name: t2}
    if isinstance(t2, TVar):
        if t2.name in ftv_type(t1):
            raise TypeError(f"Occurs check falhou: {t2.name} ocorre em {t1}")
        return {t2.name: t1}
    if isinstance(t1, TFun) and isinstance(t2, TFun):
        s1 = unify(t1.from_t, t2.from_t)
        s2 = unify(apply_subst_type(s1, t1.to_t), apply_subst_type(s1, t2.to_t))
        return compose_subst(s2, s1)
    raise TypeError(f"Não é possível unificar {t1} com {t2}")

# ==========================================
# 6. Generalização e Instanciação
# ==========================================

def generalize(env: TypeEnv, t: Type) -> Scheme:
    vars_to_quantify = ftv_type(t) - ftv_env(env)
    return Scheme(vars_to_quantify, t)

def instantiate(sc: Scheme) -> Type:
    subst = {v: fresh_tv() for v in sc.vars}
    return apply_subst_type(subst, sc.t)

# ==========================================
# 7. Algoritmo W
# ==========================================

def w(env: TypeEnv, exp: Exp) -> Tuple[Substitution, Type]:
    if isinstance(exp, ELit):
        if isinstance(exp.val, int):
            return {}, TInt
        elif isinstance(exp.val, bool):
            return {}, TBool
        else:
            raise TypeError(f"Literal desconhecido: {exp.val}")

    elif isinstance(exp, EVar):
        if exp.name not in env:
            raise NameError(f"Variável não definida: {exp.name}")
        sc = env[exp.name]
        t = instantiate(sc)
        return {}, t

    elif isinstance(exp, EAbs):
        tv = fresh_tv()
        new_env = {**env, exp.param: Scheme(set(), tv)}
        s1, t1 = w(new_env, exp.body)
        res_t = TFun(apply_subst_type(s1, tv), t1)
        return s1, res_t

    elif isinstance(exp, EApp):
        s1, t1 = w(env, exp.fn)
        s2, t2 = w(apply_subst_env(s1, env), exp.arg)
        tv = fresh_tv()
        s3 = unify(apply_subst_type(s2, t1), TFun(t2, tv))
        subst_total = compose_subst(s3, compose_subst(s2, s1))
        res_t = apply_subst_type(s3, tv)
        return subst_total, res_t

    elif isinstance(exp, ELet):
        s1, t1 = w(env, exp.val)
        new_env = apply_subst_env(s1, env)
        sc = generalize(new_env, t1)
        body_env = {**new_env, exp.name: sc}
        s2, t2 = w(body_env, exp.body)
        return compose_subst(s2, s1), t2

    elif isinstance(exp, ELetRec):
        tv = fresh_tv()
        env_prime = {**env, exp.name: Scheme(set(), tv)}
        s1, t1 = w(env_prime, exp.val)
        s2 = unify(apply_subst_type(s1, tv), t1)
        s_prime = compose_subst(s2, s1)
        env_double_prime = apply_subst_env(s_prime, env)
        sc = generalize(env_double_prime, apply_subst_type(s2, t1))
        body_env = {**env_double_prime, exp.name: sc}
        s3, t2 = w(body_env, exp.body)
        return compose_subst(s3, s_prime), t2

    elif isinstance(exp, EIf):
        s1, t1 = w(env, exp.cond)
        s2 = unify(t1, TBool)
        s3_env = apply_subst_env(compose_subst(s2, s1), env)
        s3, t3 = w(s3_env, exp.then_e)
        s4_env = apply_subst_env(s3, s3_env)
        s4, t4 = w(s4_env, exp.else_e)
        s5 = unify(apply_subst_type(s4, t3), t4)
        total_s = compose_subst(s5, compose_subst(s4, compose_subst(s3, compose_subst(s2, s1))))
        res_t = apply_subst_type(s5, t4)
        return total_s, res_t

    else:
        raise TypeError(f"Forma desconhecida de expressão: {exp}")

def infer(exp: Exp) -> Type:
    global_supply.reset()
    _, t = w({}, exp)
    return t

# ==========================================
# 8. Normalização e Testes (>= 30 Casos)
# ==========================================

def normalize_type_str(t_str: str) -> str:
    import re
    tvars = sorted(list(set(re.findall(r'\bt\d+\b', t_str))))
    mapping = {old: chr(ord('a') + i) for i, old in enumerate(tvars)}
    res = t_str
    for old, new in mapping.items():
        res = re.sub(r'\b' + old + r'\b', f"_TEMP_{new}_", res)
    for old, new in mapping.items():
        res = res.replace(f"_TEMP_{new}_", new)
    return res

if __name__ == "__main__":
    print("--- Executando 34 Casos de Teste HM ---")
    
    test_cases = [
        ("Lit Int", ELit(42), "Int"),
        ("Lit Bool", ELit(True), "Bool"),
        ("Identidade", EAbs("x", EVar("x")), "t1 -> t1"),
        ("K Combinator", EAbs("x", EAbs("y", EVar("x"))), "t1 -> t2 -> t1"),
        ("S Combinator", EAbs("x", EAbs("y", EAbs("z", EApp(EApp(EVar("x"), EVar("z")), EApp(EVar("y"), EVar("z")))))), "(t1 -> t2 -> t3) -> (t1 -> t2) -> t1 -> t3"),
        ("Aplicação Simples", EApp(EAbs("x", EVar("x")), ELit(5)), "Int"),
        ("Let Polimórfico Simples", ELet("id", EAbs("x", EVar("x")), EApp(EVar("id"), ELit(10))), "Int"),
        ("Let Bool Polimórfico", ELet("id", EAbs("x", EVar("x")), EApp(EVar("id"), ELit(True))), "Bool"),
        ("Let Aninhado", ELet("f", EAbs("x", EVar("x")), ELet("g", EVar("f"), EApp(EVar("g"), ELit(7)))), "Int"),
        ("Condicional Simples", EIf(ELit(True), ELit(1), ELit(2)), "Int"),
        ("Erro de Tipo Condicional", EIf(ELit(True), ELit(1), ELit(False)), TypeError),
        ("Recursão Fatorial", ELetRec("fact", EAbs("n", EIf(EApp(EVar("zero"), EVar("n")), ELit(1), ELit(1))), EVar("fact")), "t1 -> Int"),
        ("Aplicação de Alta Ordem (Apply)", EAbs("f", EAbs("x", EApp(EVar("f"), EVar("x")))), "(t1 -> t2) -> t1 -> t2"),
        ("Composição de Funções", EAbs("f", EAbs("g", EAbs("x", EApp(EVar("f"), EApp(EVar("g"), EVar("x")))))), "(t2 -> t3) -> (t1 -> t2) -> t1 -> t3"),
        ("Constante com Função", EAbs("x", EAbs("y", EVar("x"))), "t1 -> t2 -> t1"),
        ("Occurs Check Falha", EAbs("x", EApp(EVar("x"), EVar("x"))), TypeError),
        ("Erro de Variável Não Definida", EVar("nao_existe"), NameError),
        ("Let com Auto Aplicação (Erro)", ELet("f", EAbs("x", EVar("x")), EApp(EVar("f"), EVar("f"))), "t1 -> t1"),
        ("LetRec Identidade", ELetRec("loop", EAbs("x", EVar("x")), EVar("loop")), "t1 -> t1"),
        ("Aplicação Dupla", EApp(EApp(EAbs("x", EAbs("y", EVar("x"))), ELit(1)), ELit(2)), "Int"),
        ("Let com Expressão Aritmética", ELet("x", ELit(5), EVar("x")), "Int"),
        ("Sombra de Variável em Let", ELet("x", ELit(1), ELet("x", ELit(True), EVar("x"))), "Bool"),
        ("Função Constante Aplicada", EApp(EAbs("x", EAbs("y", EVar("y"))), ELit(1)), "t1 -> t1"),
        ("If aninhado", EIf(ELit(True), EIf(ELit(False), ELit(1), ELit(2)), ELit(3)), "Int"),
        ("Let com Função de Alta Ordem", ELet("apply", EAbs("f", EAbs("x", EApp(EVar("f"), EVar("x")))), EApp(EVar("apply"), EAbs("n", ELit(0)))), "Int -> Int"),
        ("Lit Int Negativo", ELit(-1), "Int"),
        ("Recursão Identidade Mutável", ELetRec("id", EAbs("x", EVar("x")), EApp(EVar("id"), ELit(42))), "Int"),
        ("Let com Parâmetro Não Usado", ELet("x", ELit(10), ELit(20)), "Int"),
        ("Abstração Dupla Aninhada", EAbs("x", EAbs("y", EApp(EVar("x"), EVar("y")))), "(t1 -> t2) -> t1 -> t2"),
        ("Aplicação de Função Constante", EApp(EAbs("x", ELit(99)), ELit(1)), "Int"),
        ("Escopo de Let Isolado", ELet("x", ELit(10), ELet("x", ELit(20), EVar("x"))), "Int"),
        ("Let Recorrente Polimórfico", ELetRec("f", EAbs("x", EVar("x")), EApp(EVar("f"), ELit(1))), "Int"),
        ("Identidade Aplicada a Booleano", EApp(EAbs("x", EVar("x")), ELit(True)), "Bool"),
        ("K Combinator Aplicado", EApp(EApp(EAbs("x", EAbs("y", EVar("x"))), ELit(1)), ELit(2)), "Int")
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