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
    max_retries = 2
    retries_raw = os.getenv("MAX_RETRIES")
    if retries_raw is not None and retries_raw != "":
        try:
            max_retries = int(retries_raw)
        except ValueError:
            print(f"AVISO: MAX_RETRIES '{retries_raw}' não é um inteiro válido. Usando padrão 2.")
            # max_retries permanece 2

    # 3. API_ENDPOINT: Padrão: default_api. Trata "" como ausente.
    api_endpoint_raw = os.getenv("API_ENDPOINT")
    api_endpoint = api_endpoint_raw if api_endpoint_raw and api_endpoint_raw != "" else "default_api"

    return {
        "log_level": log_level,
        "max_retries": max_retries,
        "api_endpoint": api_endpoint
    }