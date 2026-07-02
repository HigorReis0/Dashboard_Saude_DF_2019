import streamlit as st
import pandas as pd
import plotly.express as px
from repository import (get_total_procedimentos, get_distribuicao_tipo_atendimento,
                        get_distribuicao_carater_atendimento, get_top_10_estabelecimentos,
                        get_evolucao_mensal_complexidade, get_lista_estabelecimentos,
                        get_lista_complexidades)
from typing import List
import logging

logging.basicConfig(level=logging.INFO)

# --- Configuração da Página ---
st.set_page_config(
    page_title="Dashboard de Saúde Pública - DF",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Funções de Formatação ---
def format_metric(value):
    if value >= 1_000_000:
        return f"{value / 1_000_000:.1f}M"
    return f"{value:,}".replace(",", ".")

# --- Funções de Carregamento de Dados (com Cache) ---
@st.cache_data
def load_data(estabelecimentos: List[str] = None, complexidades: List[str] = None):
    with st.spinner("Processando dados em tempo real..."):
        total = get_total_procedimentos(estabelecimentos, complexidades)
        dist_tipo = get_distribuicao_tipo_atendimento(estabelecimentos, complexidades)
        dist_carater = get_distribuicao_carater_atendimento(estabelecimentos, complexidades)
        top_10 = get_top_10_estabelecimentos(estabelecimentos, complexidades)
        evolucao = get_evolucao_mensal_complexidade(estabelecimentos, complexidades)
    return total, dist_tipo, dist_carater, top_10, evolucao

def load_filter_options():
    estabelecimentos = get_lista_estabelecimentos()
    complexidades = get_lista_complexidades()
    return estabelecimentos, complexidades

# --- Sidebar (Painel de Controle) ---
st.sidebar.title("Painel de Controle")
st.sidebar.markdown("Filtre os dados para uma análise em tempo real.")

lista_estabelecimentos, lista_complexidades = load_filter_options()

selected_estabelecimentos = st.sidebar.multiselect(
    "Unidades de Saúde",
    options=lista_estabelecimentos,
    default=[]
)

selected_complexidades = st.sidebar.multiselect(
    "Complexidade do Procedimento",
    options=lista_complexidades,
    default=[]
)

# --- Carregamento dos Dados com Base nos Filtros ---
total_procedimentos, df_tipo, df_carater, df_top_10, df_evolucao = load_data(
    selected_estabelecimentos or None,
    selected_complexidades or None
)

# --- Título e Cabeçalho ---
st.title("Dashboard de Análise de Atendimentos de Saúde")
st.markdown("Análise de dados de atendimentos e consultas da rede pública do DF em 2019.")

# --- Layout do Dashboard ---

# 1. Indicadores Principais (KPIs)
st.header("Métricas Gerais")
cols = st.columns(3)
cols[0].metric("Total de Procedimentos", format_metric(total_procedimentos))

# 2. Gráficos de Distribuição
st.header("Distribuições e Proporções")
col1, col2 = st.columns(2)

with col1:
    fig_tipo = px.pie(
        df_tipo, names="TipoAtendimento", values="Quantidade",
        title="Distribuição por Tipo de Atendimento", hole=0.4,
        color_discrete_sequence=px.colors.sequential.RdBu
    )
    fig_tipo.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig_tipo, use_container_width=True)

with col2:
    fig_carater = px.bar(
        df_carater, x="CaraterAtendimento", y="Quantidade",
        title="Distribuição por Caráter de Atendimento", text_auto=True,
        color="CaraterAtendimento"
    )
    fig_carater.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", showlegend=False)
    fig_carater.update_xaxes(showgrid=False)
    fig_carater.update_yaxes(showgrid=False)
    st.plotly_chart(fig_carater, use_container_width=True)

# 3. Gráficos de Ranking e Série Temporal
st.header("Análises Detalhadas")
col1, col2 = st.columns([2, 3])

with col1:
    df_top_10_sorted = df_top_10.sort_values(by="Quantidade", ascending=True)
    fig_top10 = px.bar(
        df_top_10_sorted, y="NomeEstabelecimento", x="Quantidade",
        title="Top 10 Estabelecimentos por Volume", orientation="h", text_auto=".2s"
    )
    fig_top10.update_layout(
        yaxis_title="", paper_bgcolor="rgba(0,0,0,0)", 
        plot_bgcolor="rgba(0,0,0,0)", margin=dict(l=0, r=0, t=30, b=0)
    )
    fig_top10.update_xaxes(showgrid=False)
    fig_top10.update_yaxes(showgrid=False)
    st.plotly_chart(fig_top10, use_container_width=True)

with col2:
    fig_evolucao = px.line(
        df_evolucao, x="DataAtendimento", y="Quantidade", color="Complexidade",
        title="Evolução Mensal por Complexidade", markers=True
    )
    fig_evolucao.update_layout(
        xaxis_title="Mês", yaxis_title="Quantidade",
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)"
    )
    fig_evolucao.update_xaxes(showgrid=False)
    fig_evolucao.update_yaxes(showgrid=False)
    st.plotly_chart(fig_evolucao, use_container_width=True)

# --- Rodapé ---
st.markdown("---")
st.info("Dashboard interativo conectado a um pipeline de dados em tempo real. ADS 5º Semestre.")
