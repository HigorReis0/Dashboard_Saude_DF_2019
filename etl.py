import pandas as pd
import sqlalchemy
from sqlalchemy import text
from src.database import engine, get_db_connection
import re

# --- Parâmetros do ETL ---
CSV_PATH = '2019 - Atendimentos e Consultas _ambulatório e emergência_.csv'
STAGING_TABLE = 'StgAtendimentos'

def extract_code(description):
    """Extrai o código numérico do início de uma string (ex: '12345 - Nome' -> 12345)."""
    if not isinstance(description, str):
        return None
    match = re.match(r'^(\d+)', description)
    return int(match.group(1)) if match else None

def clean_name(description):
    """Extrai o nome após o primeiro hífen (ex: '12345 - Nome Exemplo' -> 'Nome Exemplo')."""
    if not isinstance(description, str) or ' - ' not in description:
        return description
    return description.split(' - ', 1)[1].strip()

def run_etl():
    """
    Executa o processo completo de ETL:
    1. Lê o CSV.
    2. Carrega os dados brutos para a tabela de staging.
    3. Executa SQL para transformar e carregar os dados da staging para o Star Schema.
    """
    print("Iniciando processo de ETL...")

    # --- 1. Extração e Carga para Staging ---
    print(f"Lendo dados do arquivo: {CSV_PATH}")
    try:
        df = pd.read_csv(CSV_PATH, delimiter=';', encoding='latin1')
        print(f"{len(df)} linhas lidas do CSV.")

        with get_db_connection() as connection:
            print(f"Limpando a tabela de staging [{STAGING_TABLE}]...")
            connection.execute(text(f"TRUNCATE TABLE {STAGING_TABLE}"))
            
            print(f"Carregando dados para a tabela [{STAGING_TABLE}]...")
            df.to_sql(STAGING_TABLE, con=connection, if_exists='append', index=False, chunksize=1000)
            print("Carga para staging concluída.")
            connection.commit() # Comita a transação

    except FileNotFoundError:
        print(f"ERRO CRÍTICO: O arquivo '{CSV_PATH}' não foi encontrado. O ETL não pode continuar.")
        return
    except Exception as e:
        print(f"ERRO na etapa de carga para a staging: {e}")
        return

    # --- 2. Transformação e Carga para o Modelo Dimensional (Star Schema) ---
    print("Iniciando a transformação e carga para o modelo dimensional...")
    sql_scripts = {
        "Limpeza das Tabelas": [
            "DELETE FROM FatoAtendimento;",
            "DELETE FROM DimProcedimento;",
            "DELETE FROM DimEstabelecimento;"
        ],
        "Carga DimEstabelecimento": [
            """
            INSERT INTO DimEstabelecimento (CodigoCNES, NomeEstabelecimento)
            SELECT DISTINCT 
                CAST(SUBSTRING(i_desc_estab_cnes, 1, CHARINDEX(' - ', i_desc_estab_cnes) - 1) AS INT),
                LTRIM(SUBSTRING(i_desc_estab_cnes, CHARINDEX(' - ', i_desc_estab_cnes) + 2, LEN(i_desc_estab_cnes)))
            FROM StgAtendimentos
            WHERE i_desc_estab_cnes IS NOT NULL AND CHARINDEX(' - ', i_desc_estab_cnes) > 0;
            """
        ],
        "Carga DimProcedimento": [
            """
            INSERT INTO DimProcedimento (CodigoProcedimento, NomeProcedimento, Complexidade)
            SELECT DISTINCT
                CAST(SUBSTRING(i_desc_proc_realizado, 1, CHARINDEX(' - ', i_desc_proc_realizado) - 1) AS BIGINT),
                LTRIM(SUBSTRING(i_desc_proc_realizado, CHARINDEX(' - ', i_desc_proc_realizado) + 2, LEN(i_desc_proc_realizado))),
                i_desc_complex_proc
            FROM StgAtendimentos
            WHERE i_desc_proc_realizado IS NOT NULL AND CHARINDEX(' - ', i_desc_proc_realizado) > 0;
            """
        ],
        "Carga FatoAtendimento": [
            """
            INSERT INTO FatoAtendimento (EstabelecimentoKey, ProcedimentoKey, DataAtendimento, CaraterAtendimento, Quantidade)
            SELECT
                de.EstabelecimentoKey,
                dp.ProcedimentoKey,
                DATEFROMPARTS(s.i_ano_compt, s.i_mes_compt, 1) AS DataAtendimento,
                s.i_desc_car_int_atend,
                s.i_qtd
            FROM StgAtendimentos s
            JOIN DimEstabelecimento de ON de.CodigoCNES = CAST(SUBSTRING(s.i_desc_estab_cnes, 1, CHARINDEX(' - ', s.i_desc_estab_cnes) - 1) AS INT)
            JOIN DimProcedimento dp ON dp.CodigoProcedimento = CAST(SUBSTRING(s.i_desc_proc_realizado, 1, CHARINDEX(' - ', s.i_desc_proc_realizado) - 1) AS BIGINT)
            """
        ]
    }

    try:
        with get_db_connection() as connection:
            for stage, scripts in sql_scripts.items():
                print(f"Executando etapa: {stage}...")
                for script in scripts:
                    connection.execute(text(script))
                connection.commit()
            print("Carga do modelo dimensional concluída com sucesso.")
    except Exception as e:
        print(f"ERRO na etapa de transformação e carga: {e}")
        return

    print("Processo de ETL finalizado.")

if __name__ == "__main__":
    run_etl()
