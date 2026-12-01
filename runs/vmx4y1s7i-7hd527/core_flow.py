import os

class CoreFlow:
    """
    Representa um fluxo de trabalho core que depende de configurações de ambiente.
    """
    def __init__(self, log_level: str, max_retries: int):
        self.log_level = log_level
        self.max_retries = max_retries
        print(f"CoreFlow inicializado: Log={self.log_level}, Retries={self.max_retries}")

    def execute(self):
        """Simula a execução do fluxo, dependendo das configurações."""
        if self.max_retries > 2:
            print("Executando com alta tolerância a falhas (Retries > 2).")
        else:
            print("Executando com tolerância padrão.")
        
        if self.log_level == "DEBUG":
            print("Detalhes de debug ativados.")
        elif self.log_level == "ERROR":
            print("Apenas logs de erro serão considerados.")
        else:
            print(f"Log no nível {self.log_level}.")
