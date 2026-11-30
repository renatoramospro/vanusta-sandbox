def test_vague_vs_auditable():
    # Equívoco Comum: Métrica vaga
    vaga = "tempo de resposta rápido"
    # Cenário de teste simulado (não executável em produção, mas demonstra a falha conceitual)
    try:
        # Simulação de um sistema que é "rápido" para um usuário, mas lento para outro
        if "rápido" in vaga:
            print("Falha Conceitual: 'Rápido' não é auditável. Um sistema pode ser rápido para 1 usuário e lento para 100.")
            assert False, "Métrica vaga falhou no teste de auditabilidade."
    except AssertionError as e:
        print(f"Contraexemplo de falha (Vago): {e}")

    # Cenário Auditável
    auditable_metric = "Latência <= 250ms"
    print(f"Sucesso Conceitual: '{auditable_metric}' é mensurável e auditável.")

test_vague_vs_auditable()