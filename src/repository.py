import pandas as pd
from sqlalchemy import text
from database import get_db_connection
from typing import List

class AtendimentoRepository:
    """
    Camada de acesso a dados (Repository Pattern).
    Abstrai as consultas SQL em métodos que retornam DataFrames Pandas.
    """

@staticmethod
def _build_where_clause(estabelecimentos: list = None, complexidades: list = None) -> tuple:
        """
        Helper method para construir cláusulas WHERE dinâmicas e seguras.
        Expande listas em múltiplos parâmetros nomeados individuais para total suporte ao pyodbc.
        """
        clauses = []
        params = {}
        
        if estabelecimentos:
            # Converte para lista caso venha tupla ou valor único
            estabs = list(estabelecimentos) if isinstance(estabelecimentos, (list, tuple)) else [estabelecimentos]
            estab_keys = [f"e_{i}" for i in range(len(estabs))]
            
            # BUGFIX: Corrigido de stab_keys para estab_keys
            clauses.append(f"NomeEstabelecimento IN ({', '.join([':' + k for k in estab_keys])})")
            
            # Popula o dicionário de parâmetros: {'e_0': 'Hospital A', 'e_1': 'Hospital B'}
            for key, val in zip(estab_keys, estabs):
                params[key] = val
            
        if complexidades:
            # Converte para lista caso venha tupla ou valor único
            comps = list(complexidades) if isinstance(complexidades, (list, tuple)) else [complexidades]
            comp_keys = [f"c_{i}" for i in range(len(comps))]
            
            # Cria a string: Complexidade IN (:c_0, :c_1, ...)
            clauses.append(f"Complexidade IN ({', '.join([':' + k for k in comp_keys])})")
            
            # Popula o dicionário de parâmetros: {'c_0': 'Atenção Básica', 'c_1': 'Média Complexidade'}
            for key, val in zip(comp_keys, comps):
                params[key] = val
            
        where_str = " AND ".join(clauses)
        if where_str:
            where_str = "WHERE " + where_str
            
        return where_str, params

@staticmethod
def get_total_procedimentos(estabelecimentos: List[str] = None, complexidades: List[str] = None) -> int:
        """Busca o número total de procedimentos, com filtros opcionais."""
        where_clause, params = AtendimentoRepository._build_where_clause(estabelecimentos, complexidades)
        query_string = f"SELECT SUM(CAST(Quantidade AS BIGINT)) AS Total FROM VwDashboardAtendimentos {where_clause};"
        query = text(query_string)
        
        try:
            with get_db_connection() as connection:
                result = pd.read_sql_query(query, connection, params=params)
            return int(result.iloc[0, 0]) if not result.empty else 0
        except Exception as e:
            print(f"Erro ao buscar total de procedimentos: {e}")
            return 0

@staticmethod
def get_distribuicao_tipo_atendimento(estabelecimentos: List[str] = None, complexidades: List[str] = None) -> pd.DataFrame:
        """Busca a distribuição por tipo de atendimento, com filtros."""
        where_clause, params = AtendimentoRepository._build_where_clause(estabelecimentos, complexidades)
        query_string = f"""
            SELECT TipoAtendimento, SUM(Quantidade) AS Quantidade
            FROM VwDashboardAtendimentos
            {where_clause}
            GROUP BY TipoAtendimento;
        """
        query = text(query_string)
        with get_db_connection() as connection:
            return pd.read_sql_query(query, connection, params=params)

@staticmethod
def get_distribuicao_carater_atendimento(estabelecimentos: List[str] = None, complexidades: List[str] = None) -> pd.DataFrame:
        """Busca a distribuição por caráter de atendimento, com filtros."""
        base_where, params = AtendimentoRepository._build_where_clause(estabelecimentos, complexidades)
        # Adiciona condição específica do método à cláusula WHERE
        specific_condition = "CaraterAtendimento IS NOT NULL AND CaraterAtendimento != ''"
        if base_where: 
            where_clause = f"{base_where} AND {specific_condition}"
        else:
            where_clause = f"WHERE {specific_condition}"

        query_string = f"""
            SELECT CaraterAtendimento, SUM(Quantidade) AS Quantidade
            FROM VwDashboardAtendimentos
            {where_clause}
            GROUP BY CaraterAtendimento;
        """
        query = text(query_string)
        with get_db_connection() as connection:
            return pd.read_sql_query(query, connection, params=params)

@staticmethod
def get_top_10_estabelecimentos(estabelecimentos: List[str] = None, complexidades: List[str] = None) -> pd.DataFrame:
    """Busca o Top 10 estabelecimentos, com filtros."""
    where_clause, params = AtendimentoRepository._build_where_clause(estabelecimentos, complexidades)
    query_string = f"""
        SELECT TOP 10 NomeEstabelecimento, SUM(Quantidade) AS Quantidade
        FROM VwDashboardAtendimentos
        {where_clause}
        GROUP BY NomeEstabelecimento
        ORDER BY Quantidade DESC;
    """
    query = text(query_string)
    with get_db_connection() as connection:
        return pd.read_sql_query(query, connection, params=params)

@staticmethod
def get_evolucao_mensal_complexidade(estabelecimentos: List[str] = None, complexidades: List[str] = None) -> pd.DataFrame:
    """Busca a evolução mensal por complexidade, com filtros."""
    where_clause, params = AtendimentoRepository._build_where_clause(estabelecimentos, complexidades)
    query_string = f"""
        SELECT DataAtendimento, Complexidade, SUM(Quantidade) AS Quantidade
        FROM VwDashboardAtendimentos
        {where_clause}
        GROUP BY DataAtendimento, Complexidade
        ORDER BY DataAtendimento ASC;
    """
    query = text(query_string)
    with get_db_connection() as connection:
        df = pd.read_sql_query(query, connection, params=params)
        if not df.empty:
            df["DataAtendimento"] = pd.to_datetime(df["DataAtendimento"])
        return df

    # --- Métodos para popular filtros --- 
@staticmethod
def get_lista_estabelecimentos() -> List[str]:
    """Retorna uma lista única de nomes de estabelecimentos."""
    query = text("SELECT DISTINCT NomeEstabelecimento FROM VwDashboardAtendimentos ORDER BY NomeEstabelecimento;")
    try:
        with get_db_connection() as connection:
            df = pd.read_sql_query(query, connection)
        return df["NomeEstabelecimento"].tolist()
    except Exception as e:
        print(f"Erro ao buscar lista de estabelecimentos: {e}")
        return []

@staticmethod
def get_lista_complexidades() -> List[str]:
    """Retorna uma lista única de complexidades."""
    query = text("SELECT DISTINCT Complexidade FROM VwDashboardAtendimentos WHERE Complexidade IS NOT NULL AND Complexidade != '' ORDER BY Complexidade;")
    try:
        with get_db_connection() as connection:
            df = pd.read_sql_query(query, connection)
        return df["Complexidade"].tolist()
    except Exception as e:
        print(f"Erro ao buscar lista de complexidades: {e}")
        return []
