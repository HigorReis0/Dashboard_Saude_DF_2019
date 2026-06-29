# Pipeline de Dados de Saúde Pública (DF) - Projeto Final

Este projeto consiste na criação de um pipeline de dados completo, desde a ingestão de dados brutos de saúde pública do Distrito Federal até a visualização em um dashboard interativo. O objetivo é demonstrar as melhores práticas de engenharia de software e arquitetura de dados em um cenário analítico.

## Arquitetura

A solução foi construída seguindo uma arquitetura multicamada e um modelo de dados dimensional para otimizar as consultas analíticas.

1.  **Modelo de Dados (Star Schema):** O banco de dados no SQL Server é estruturado com uma tabela **Fato** (`FatoAtendimento`) central, cercada por **Dimensões** (`DimEstabelecimento`, `DimProcedimento`). Uma tabela de **Staging** (`StgAtendimentos`) é usada para a ingestão inicial e uma **View Analítica** (`VwDashboardAtendimentos`) pré-agrega e prepara os dados para o dashboard.

2.  **Aplicação Python:**
    *   **`app.py` (Frontend):** A interface de usuário, construída com Streamlit, é responsável apenas pela renderização dos componentes visuais. Ela não contém nenhuma lógica de negócio ou query SQL.
    *   **`repository.py` (Camada de Acesso a Dados):** Implementa o *Repository Pattern*. Abstrai todas as interações com o banco de dados em métodos estáticos e seguros, protegendo contra SQL Injection ao usar `sqlalchemy.text()`.
    *   **`database.py` e `config.py` (Infraestrutura):** Gerenciam a conexão com o banco de dados e as configurações do ambiente, seguindo o princípio de "Config" do The Twelve-Factor App.
    *   **`etl.py` (Processo de ETL):** Um script dedicado para realizar a Extração, Transformação e Carga dos dados do CSV para o banco de dados estruturado.

## Tech Stack

*   **Banco de Dados:** SQL Server (local)
*   **Linguagem & Scripts:** Python 3.x
*   **Conectividade com BD:** SQLAlchemy + PyODBC
*   **Manipulação de Dados:** Pandas
*   **Frontend (Dashboard):** Streamlit
*   **Variáveis de Ambiente:** python-dotenv

## Estrutura do Projeto

```
/
├── database/
│   ├── star_schema.sql       # DDL para criar as tabelas e relacionamentos
│   └── views_analytics.sql   # DDL para criar a view analítica
├── src/
│   ├── config.py             # Lê as variáveis de ambiente do .env
│   ├── database.py           # Configura a conexão com o banco (SQLAlchemy Engine)
│   ├── repository.py         # Camada de acesso a dados com as queries SQL
│   └── app.py                # Aplicação principal do dashboard Streamlit
├── .env.example              # Template para o arquivo de credenciais
├── etl.py                    # Script para executar o processo de ETL
├── requirements.txt          # Lista de dependências Python
└── README.md                 # Esta documentação
```

## Como Executar o Projeto

Siga os passos abaixo para configurar e executar o ambiente localmente.

### Pré-requisitos

*   Python 3.8 ou superior.
*   SQL Server instalado e em execução.
*   O arquivo `2019 - Atendimentos e Consultas _ambulatório e emergência_.csv` presente na raiz do projeto.

### Passo 1: Clone o Repositório

```bash
git clone <URL_DO_REPOSITORIO>
cd <NOME_DO_DIRETORIO>
```

### Passo 2: Configure as Variáveis de Ambiente

1.  Crie uma cópia do arquivo `.env.example` e renomeie-a para `.env`.
2.  Abra o arquivo `.env` e edite a variável `DB_CONNECTION_STRING` com as suas credenciais do SQL Server.

    ```
    # Exemplo:
    DB_CONNECTION_STRING="mssql+pyodbc://seu_usuario:sua_senha@seu_servidor/seu_banco?driver=ODBC+Driver+17+for+SQL+Server"
    ```

### Passo 3: Instale as Dependências

Crie um ambiente virtual e instale as bibliotecas necessárias.

```bash
python -m venv .venv
source .venv/bin/activate  # No Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### Passo 4: Crie e Estruture o Banco de Dados

1.  No seu SQL Server, crie um novo banco de dados (ex: `SaudePublicaDF`).
2.  Execute o script `database/star_schema.sql` para criar as tabelas.
3.  Execute o script `database/views_analytics.sql` para criar a view.

### Passo 5: Execute o Processo de ETL

Para popular o banco de dados com os dados do CSV, execute o script de ETL. Este processo pode levar alguns instantes.

```bash
python etl.py
```

### Passo 6: Inicie o Dashboard

Com o banco de dados populado, inicie a aplicação Streamlit.

```bash
streamlit run src/app.py
```

Abra o seu navegador no endereço local fornecido pelo Streamlit (geralmente `http://localhost:8501`) para ver o dashboard em ação.
