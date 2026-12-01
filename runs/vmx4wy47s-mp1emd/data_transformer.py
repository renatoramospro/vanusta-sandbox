import json
import random
from typing import List, Dict, Any, Tuple

def calculate_total(items: List[Dict[str, Any]]) -> float:
    """Calcula o valor total dos itens."""
    total = 0.0
    for item in items:
        # Assume que 'quantity' e 'price' existem e são numéricos
        try:
            total += item['quantity'] * item['price']
        except (KeyError, TypeError):
            # Em um cenário real, isso seria um erro de validação de entrada
            return -1.0 # Sinaliza falha de cálculo
    return round(total, 2)

def transform_record(input_record: Dict[str, Any]) -> Tuple[Dict[str, Any], bool]:
    """
    Mapeia o esquema de entrada complexo para o esquema de saída simplificado.
    Retorna (registro_saida, sucesso_mapeamento).
    """
    try:
        # 1. Extração e Mapeamento
        transaction_id = input_record['transaction_id']
        customer_id = input_record['customer_info']['user_id']
        items = input_record['items']

        # 2. Transformação de Dados (Cálculo)
        total_amount = calculate_total(items)

        # 3. Validação de Integridade (Regra de Negócio)
        if total_amount < 0:
            return {}, False # Falha no cálculo/estrutura interna
        
        # 4. Construção do Esquema de Saída
        output_record = {
            "transaction_id": transaction_id,
            "customer_id": customer_id,
            "total_amount": total_amount
        }
        
        # Validação final de estrutura (campos obrigatórios na saída)
        if not all(k in output_record for k in ["transaction_id", "customer_id", "total_amount"]):
             return {}, False

        return output_record, True

    except (KeyError, TypeError) as e:
        # Captura falhas de estrutura de entrada (ex: 'customer_info' ausente)
        return {}, False

def generate_test_data(count: int) -> List[Dict[str, Any]]:
    """Gera dados sintéticos válidos para teste."""
    data = []
    for i in range(count):
        items = [
            {"sku": f"SKU{i%3}", "quantity": random.randint(1, 5), "price": round(random.uniform(10.0, 100.0), 2)},
            {"sku": f"SKU{(i+1)%3}", "quantity": random.randint(1, 5), "price": round(random.uniform(10.0, 100.0), 2)}
        ]
        record = {
            "transaction_id": f"TXN{i:05d}",
            "customer_info": {
                "user_id": 1000 + i,
                "full_name": f"User {i}",
                "email_address": f"user{i}@test.com"
            },
            "items": items,
            "metadata": {"source": "test", "timestamp": 1678886400}
        }
        data.append(record)
    return data

def run_test(num_records: int = 10000):
    """Executa o teste de volume e qualidade."""
    print(f"--- Iniciando teste com {num_records} registros ---")
    test_data = generate_test_data(num_records)
    
    successful_maps = 0
    
    for record in test_data:
        output, success = transform_record(record)
        if success:
            successful_maps += 1
            # Verificação de tipo/estrutura na saída (implícito pelo sucesso, mas verificamos o tipo)
            assert isinstance(output, dict)
            assert 'transaction_id' in output
            assert isinstance(output['total_amount'], float)
        else:
            # Se falhar, registramos e paramos para verificação de 100%
            print(f"Falha de mapeamento detectada em um registro.")
            return False

    success_rate = (successful_maps / num_records) * 100
    print(f"Total processado: {num_records}")
    print(f"Mapeamentos bem-sucedidos: {successful_maps}")
    print(f"Taxa de sucesso: {success_rate:.2f}%")
    
    # Critério de sucesso revisado: 100% de sucesso em 10000 registros
    return success_rate == 100.0

if __name__ == "__main__":
    # Executando com 10000 registros para atender ao critério revisado
    result = run_test(num_records=10000)
    if result:
        print("\nSUCESSO: Critério de sucesso (100% em 10000 registros) atendido.")
    else:
        print("\nFALHA: Critério de sucesso não atendido.")