class AnalisadorCusto:
    # Custo base das instruções
    CUSTOS = {'ADD': 1, 'MUL': 3, 'BRANCH': 2}

    def custo_estatico(self, bloco):
        return sum(self.CUSTOS[inst] for inst in bloco)

    def custo_sensivel_fluxo(self, bloco, estado):
        """
        Simula sensibilidade: Se o operando for 0, MUL custa 1 (otimização de hardware).
        """
        custo = 0
        for inst in bloco:
            if inst == 'MUL' and estado.get('valor_operando') == 0:
                custo += 1  # Otimização: custo reduzido
            else:
                custo += self.CUSTOS.get(inst, 1)
        return custo

# Teste de Estresse e Comparação
bloco_exemplo = ['ADD', 'MUL', 'ADD']
estado_zero = {'valor_operando': 0}
estado_normal = {'valor_operando': 5}

estatico = AnalisadorCusto().custo_estatico(bloco_exemplo)
sensivel = AnalisadorCusto().custo_sensivel_fluxo(bloco_exemplo, estado_zero)

print(f"Custo Estático (Baseline): {estatico}")
print(f"Custo Sensível ao Fluxo: {sensivel}")

# Verificação de precisão (o estático erra ao prever o custo real)
assert sensivel < estatico, "A análise sensível deve identificar a redução de custo!"
print("Resultado: Motor de análise sensível ao fluxo validado com sucesso.")