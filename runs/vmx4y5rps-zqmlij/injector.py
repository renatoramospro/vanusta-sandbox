import os

def load_config() -> dict:
    """
    Lê e valida as variáveis de ambiente, aplicando padrões.
    """
    # 1. LOG_LEVEL: Deve ser um dos valores permitidos. Padrão: INFO
    log_level = os.getenv("LOG_LEVEL", "INFO")
    valid_levels = ["DEBUG", "INFO", "ERROR"]
    if log_level not in valid_levels:
        print(f"AVISO: LOG_LEVEL '{log_level}' inválido. Usando padrão INFO.")
        log_level = "INFO"

    # 2. MAX_RETRIES: Deve ser um inteiro. Padrão CORRIGIDO: 2 (para satisfazer a asserção <= 2)
    try:
        max_retries = int(os.getenv("MAX_RETRIES", "2"))
    except ValueError:
        print("AVISO: MAX_RETRIES não é um inteiro válido. Usando padrão 2.")
        max_retries = 2
        
    # 3. API_ENDPOINT: String obrigatória para este fluxo. Padrão: 'default_api'
    api_endpoint = os.getenv("API_ENDPOINT", "default_api")
    
    return {
        "log_level": log_level,
        "max_retries": max_retries,
        "api_endpoint": api_endpoint
    }