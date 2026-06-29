import pandas as pd
from sqlalchemy import text
from src.database import get_db_connection

class AtendimentoRepository:
    """
    Camada de acesso a dados (Repository Pattern).
    Abstrai as consultas SQL em métodos estáticos que retornam DataFrames Pandas.
    As queries são executadas contra a view analítica VwDashboardAtendimentos para simplicidade e performance.
    """

    @staticmethod
    def get_total_procedimentos() -> int:
        """
        Busca o número total absoluto de procedimentos realizados.
        Pergunta de Negócio 1.
        """
        query = text("SELECT SUM(CAST(Quantidade AS BIGINT)) AS Total FROM VwDashboardAtendimentos;")
        try:
            with get_db_connection() as connection:
                result = pd.read_sql_query(query, connection)
            # O resultado é um DataFrame de uma linha e uma coluna. Acessamos com .iloc[0, 0]
            return int(result.iloc[0, 0]) if not result.empty else 0
        except Exception as e:
            print(f"Erro ao buscar total de procedimentos: {e}")
            return 0

    @staticmethod
    def get_distribuicao_tipo_atendimento() -> pd.DataFrame:
        """
        Busca a distribuição de atendimentos por tipo (Emergência vs. Ambulatorial).
        Pergunta de Negócio 2.
        """
        query = text("""
            SELECT
                TipoAtendimento,
                SUM(Quantidade) AS Quantidade
            FROM VwDashboardAtendimentos
            GROUP BY TipoAtendimento;
        """)
        with get_db_connection() as connection:
            return pd.read_sql_query(query, connection)

    @staticmethod
    def get_distribuicao_carater_atendimento() -> pd.DataFrame:
        """
        Busca a distribuição volumétrica por caráter de atendimento (BPA-C vs. Eletivo).
        Pergunta de Negócio 3.
        """
        query = text("""
            SELECT
                CaraterAtendimento,
                SUM(Quantidade) AS Quantidade
            FROM VwDashboardAtendimentos
            WHERE CaraterAtendimento IS NOT NULL AND CaraterAtendimento != ''
            GROUP BY CaraterAtendimento;
        """)
        with get_db_connection() as connection:
            return pd.read_sql_query(query, connection)

    @staticmethod
    def get_top_10_estabelecimentos() -> pd.DataFrame:
        """
        Busca o Top 10 estabelecimentos de saúde com maior carga operacional.
        Pergunta de Negócio 4.
        """
        # A sintaxe TOP 10 é específica do SQL Server. Para outros bancos, seria LIMIT 10.
        query = text("""
            SELECT TOP 10
                NomeEstabelecimento,
                SUM(Quantidade) AS Quantidade
            FROM VwDashboardAtendimentos
            GROUP BY NomeEstabelecimento
            ORDER BY Quantidade DESC;
        """)
        with get_db_connection() as connection:
            return pd.read_sql_query(query, connection)

    @staticmethod
    def get_evolucao_mensal_complexidade() -> pd.DataFrame:
        """
        Busca a evolução temporal mensal segmentada pelo nível de complexidade.
        Pergunta de Negócio 5.
        """
        query = text("""
            SELECT
                DataAtendimento,
                Complexidade,
                SUM(Quantidade) AS Quantidade
            FROM VwDashboardAtendimentos
            GROUP BY DataAtendimento, Complexidade
            ORDER BY DataAtendimento ASC;
        """)
        with get_db_connection() as connection:
            df = pd.read_sql_query(query, connection)
            # Garantir que a data seja do tipo datetime para manipulação e gráficos
            df['DataAtendimento'] = pd.to_datetime(df['DataAtendimento'])
            return df
