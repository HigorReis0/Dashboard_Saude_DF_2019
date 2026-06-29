from sqlalchemy import create_engine, Engine
from sqlalchemy.orm import sessionmaker
from src.config import settings

# O engine é a fonte de conectividade do SQLAlchemy para o banco de dados.
# Ele é criado uma única vez por aplicação, seguindo o padrão Singleton.
engine: Engine = None
try:
    engine = create_engine(
        settings.DB_CONNECTION_STRING,
        echo=False,  # Defina como True para ver os comandos SQL gerados no console
        pool_pre_ping=True,  # Habilita um teste de conexão antes de usar uma conexão do pool
        pool_recycle=3600,   # Recicla conexões após 1 hora
    )
except Exception as e:
    # Adiciona um tratamento de erro mais informativo na inicialização
    print(f"Erro Crítico: Não foi possível criar o engine do banco de dados.")
    print(f"Verifique a sua DB_CONNECTION_STRING no arquivo .env e a disponibilidade do banco.")
    raise ConnectionError(f"Falha na conexão com o banco de dados: {e}")


# SessionLocal é uma fábrica para novas sessões do banco de dados (não é uma sessão em si).
# Use esta fábrica para criar uma sessão em partes da sua aplicação quando precisar interagir com o ORM.
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db_connection():
    """
    Função utilitária para obter uma conexão direta do pool de conexões do engine.
    É útil para executar queries com pandas (read_sql) ou SQL puro onde um cursor é preferível.
    A conexão deve ser fechada manualmente após o uso (ex: with get_db_connection() as conn: ...)
    """
    return engine.connect()
