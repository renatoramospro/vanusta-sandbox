import os

def load_config() -> dict:
    """
    Lê e valida as variáveis de ambiente, aplicando padrões de forma robusta.
    """
    # 1. LOG_LEVEL: Case-insensitive. Padrão: INFO
    log_level_raw = os.getenv("LOG_LEVEL")
    log_level = log_level_raw.upper() if log_level_raw else "INFO"
    valid_levels = ["DEBUG", "INFO", "ERROR"]
    if log_level not in valid_levels:
        print(f"AVISO: LOG_LEVEL '{log_level_raw}' inválido. Usando padrão INFO.")
        log_level = "INFO"

    # 2. MAX_RETRIES: Deve ser um inteiro. Padrão: 2
    try:
        # Usamos o padrão "2" se a chave não existir
        max_retries_str = os.getenv("MAX_RETRIES", "2")
        max_retries = int(max_retries_str)
    except ValueError:
        print("AVISO: MAX_RETRIES não é um inteiro válido. Usando padrão 2.")
        max_retries = 2
        
    # 3. API_ENDPOINT: Trata string vazia como ausente. Padrão: 'default_api'
    api_endpoint_raw = os.getenv("API_ENDPOINT")
    if api_endpoint_raw is None or api_endpoint_raw == "":
        api_endpoint = "default_api"
    else:
        api_endpoint = api_endpoint_raw
    
    return {
        "log_level": log_level,
        "max_retries": max_retries,
        "api_endpoint": api_endpoint
    }