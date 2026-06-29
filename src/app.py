import streamlit as st
import pandas as pd
import plotly.express as px
from src.repository import AtendimentoRepository

# --- Configuração da Página ---
st.set_page_config(
    page_title="Dashboard de Saúde Pública - DF",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Funções de Carregamento de Dados (com Cache) ---
# O decorator @st.cache_data garante que a consulta ao banco de dados só seja executada uma vez,
# tornando o dashboard mais rápido e responsivo. O cache é limpo se o código da função mudar.

@st.cache_data
def load_total_procedimentos():
    return AtendimentoRepository.get_total_procedimentos()

@st.cache_data
def load_distribuicao_tipo():
    return AtendimentoRepository.get_distribuicao_tipo_atendimento()

@st.cache_data
def load_distribuicao_carater():
    return AtendimentoRepository.get_distribuicao_carater_atendimento()

@st.cache_data
def load_top_10_estabelecimentos():
    return AtendimentoRepository.get_top_10_estabelecimentos()

@st.cache_data
def load_evolucao_mensal():
    return AtendimentoRepository.get_evolucao_mensal_complexidade()

# --- Título e Cabeçalho ---
st.title("Dashboard de Análise de Atendimentos de Saúde")
st.markdown("Análise de dados de atendimentos e consultas da rede pública do DF em 2019.")

# --- Carregamento dos Dados ---
# Os dados são carregados uma vez e mantidos em cache.
total_procedimentos = load_total_procedimentos()
df_tipo_atendimento = load_distribuicao_tipo()
df_carater_atendimento = load_distribuicao_carater()
df_top_10_estabelecimentos = load_top_10_estabelecimentos()
df_evolucao_complexidade = load_evolucao_mensal()

# --- Layout do Dashboard ---

# 1. Indicadores Principais (KPIs)
st.header("Métricas Gerais")
col1, col2, col3 = st.columns(3)

with col1:
    st.metric(label="Total de Procedimentos Realizados", value=f"{total_procedimentos:,}".replace(",", "."))

# 2. Gráficos de Distribuição
st.header("Distribuições e Proporções")
col1, col2 = st.columns(2)

with col1:
    # Gráfico 1: Distribuição Percentual de Emergência vs. Ambulatorial (Rosca)
    fig_tipo = px.pie(
        df_tipo_atendimento,
        names='TipoAtendimento',
        values='Quantidade',
        title='Distribuição por Tipo de Atendimento (Emergência vs. Ambulatorial)',
        hole=0.4,
        color_discrete_sequence=px.colors.sequential.RdBu
    )
    st.plotly_chart(fig_tipo, use_container_width=True)

with col2:
    # Gráfico 2: Distribuição por Caráter de Atendimento (Barra)
    fig_carater = px.bar(
        df_carater_atendimento,
        x='CaraterAtendimento',
        y='Quantidade',
        title="Distribuição por Caráter de Atendimento",
        text_auto=True,
        color='CaraterAtendimento'
    )
    st.plotly_chart(fig_carater, use_container_width=True)

# 3. Gráficos de Ranking e Série Temporal
st.header("Análises Detalhadas")
col1, col2 = st.columns([2, 3]) # Coluna da esquerda um pouco menor

with col1:
    # Gráfico 3: Top 10 Estabelecimentos
    df_top_10_estabelecimentos_sorted = df_top_10_estabelecimentos.sort_values(by="Quantidade", ascending=True)
    fig_top10 = px.bar(
        df_top_10_estabelecimentos_sorted,
        y='NomeEstabelecimento',
        x='Quantidade',
        title="Top 10 Estabelecimentos por Volume de Atendimentos",
        orientation='h',
        text_auto='.2s'
    )
    fig_top10.update_layout(yaxis_title="")
    st.plotly_chart(fig_top10, use_container_width=True)

with col2:
    # Gráfico 4: Evolução Temporal por Complexidade (Linha)
    fig_evolucao = px.line(
        df_evolucao_complexidade,
        x="DataAtendimento",
        y="Quantidade",
        color='Complexidade',
        title="Evolução Mensal de Atendimentos por Complexidade",
        markers=True
    )
    fig_evolucao.update_layout(xaxis_title="Mês", yaxis_title="Quantidade de Procedimentos")
    st.plotly_chart(fig_evolucao, use_container_width=True)

# --- Rodapé ---
st.markdown("---")
st.info(
    "**Como executar este projeto:**\n"
    "1. Configure seu arquivo `.env` a partir do `.env.example`.\n"
    "2. Instale as dependências: `pip install -r requirements.txt`.\n"
    "3. Execute o script de ETL para popular o banco: `python etl.py`.\n"
    "4. Rode o dashboard: `streamlit run src/app.py`."
)
