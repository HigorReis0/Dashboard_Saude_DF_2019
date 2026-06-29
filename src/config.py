import os
from dotenv import load_dotenv

# Carrega as variáveis de ambiente do arquivo .env que deve estar na raiz do projeto
load_dotenv()

class Settings:
    """
    Classe para gerenciar as configurações da aplicação.
    Lê as variáveis de ambiente e as expõe de forma segura e centralizada.
    Valida a existência de variáveis críticas na inicialização.
    """
    DB_CONNECTION_STRING: str = os.getenv("DB_CONNECTION_STRING")

    if not DB_CONNECTION_STRING:
        raise ValueError(
            "A variável de ambiente DB_CONNECTION_STRING não foi definida. "
            "Crie um arquivo .env na raiz do projeto a partir do .env.example e defina a variável."
        )

# Instância única das configurações para ser importada e usada em toda a aplicação.
settings = Settings()
