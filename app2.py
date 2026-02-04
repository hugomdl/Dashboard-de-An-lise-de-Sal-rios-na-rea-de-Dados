import streamlit as st
import pandas as pd
import plotly.express as px

# --- Configuração da Página ---
st.set_page_config(
    page_title="Data Salary Analytics Pro", 
    page_icon="📊", 
    layout="wide"
)

# --- Carregamento de Dados ---
@st.cache_data
def load_data():
    url = "https://raw.githubusercontent.com/vqrca/dashboard_salarios_dados/refs/heads/main/dados-imersao-final.csv"
    return pd.read_csv(url)

df = load_data()

# --- Estilo Fixo: MODO ESCURO ---
st.markdown("""
    <style>
    /* Fundo da aplicação e textos */
    .stApp {
        background-color: #0e1117;
        color: #ffffff;
    }
    
    /* Customização dos Cards de Métricas */
    [data-testid="stMetric"] {
        background-color: #1d2129 !important;
        padding: 20px;
        border-radius: 12px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.5);
        border: 1px solid #3b82f633;
    }
    
    /* Estilização das Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 10px;
        background-color: #0e1117;
    }
    .stTabs [data-baseweb="tab"] {
        background-color: #1d2129;
        border-radius: 5px 5px 0 0;
        padding: 10px 20px;
        color: #ffffff;
    }
    
    /* Barra Lateral */
    [data-testid="stSidebar"] {
        background-color: #111827;
    }
    </style>
    """, unsafe_allow_html=True)

# Variáveis globais de tema para os gráficos
PLOT_TEMPLATE = "plotly_dark"
ACCENT_COLOR = "#3b82f6"

# --- Barra Lateral (Filtros) ---
with st.sidebar:
    st.header("🔍 Filtros")
    anos = st.multiselect("Ano", sorted(df['ano'].unique()), default=df['ano'].unique())
    senioridade = st.multiselect("Senioridade", sorted(df['senioridade'].unique()), default=df['senioridade'].unique())
    contrato = st.multiselect("Contrato", sorted(df['contrato'].unique()), default=df['contrato'].unique())
    tamanho = st.multiselect("Tamanho da Empresa", sorted(df['tamanho_empresa'].unique()), default=df['tamanho_empresa'].unique())
    
    st.divider()
    st.subheader("📥 Exportar")
    csv = df.to_csv(index=False).encode('utf-8')
    st.download_button("Baixar CSV", data=csv, file_name='salarios_dados_dark.csv', use_container_width=True)

# --- Filtragem ---
df_f = df[
    (df['ano'].isin(anos)) & 
    (df['senioridade'].isin(senioridade)) & 
    (df['contrato'].isin(contrato)) & 
    (df['tamanho_empresa'].isin(tamanho))
]

# --- Título Principal ---
st.title("🎲 Dashboard de Salários na Área de Dados")
st.markdown("---")

if not df_f.empty:
    # --- KPIs ---
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Média Salarial", f"US$ {df_f['usd'].mean():,.0f}")
    m2.metric("Salário Máximo", f"US$ {df_f['usd'].max():,.0f}")
    m3.metric("Total de Registros", f"{len(df_f):,}")
    m4.metric("Cargo mais Frequente", df_f['cargo'].mode()[0])

    # --- Organização em Abas ---
    tab1, tab2, tab3 = st.tabs(["📊 Gráficos Principais", "🌍 Análise Geográfica", "📄 Base de Dados"])

    with tab1:
        col1, col2 = st.columns(2)
        
        with col1:
            # 1. Top 10 Cargos
            top_cargos = df_f.groupby('cargo')['usd'].mean().nlargest(10).sort_values().reset_index()
            fig_bar = px.bar(top_cargos, x='usd', y='cargo', orientation='h',
                             title="Top 10 Cargos por Média Salarial",
                             template=PLOT_TEMPLATE, color='usd', 
                             color_continuous_scale='Viridis')
            st.plotly_chart(fig_bar, use_container_width=True)

            # 2. Proporção de Trabalho Remoto
            remoto_contagem = df_f['remoto'].value_counts().reset_index()
            fig_pie = px.pie(remoto_contagem, names='remoto', values='count', 
                             title='Proporção dos Tipos de Trabalho', 
                             hole=0.5, template=PLOT_TEMPLATE)
            st.plotly_chart(fig_pie, use_container_width=True)

        with col2:
            # 3. Histograma de Distribuição
            fig_hist = px.histogram(df_f, x='usd', nbins=30, 
                                    title="Distribuição de Salários Anuais",
                                    template=PLOT_TEMPLATE, color_discrete_sequence=[ACCENT_COLOR])
            st.plotly_chart(fig_hist, use_container_width=True)

            # 4. Evolução Temporal
            evo_ano = df_f.groupby('ano')['usd'].mean().reset_index()
            fig_line = px.line(evo_ano, x='ano', y='usd', 
                               title="Evolução da Média Salarial por Ano",
                               markers=True, template=PLOT_TEMPLATE)
            fig_line.update_traces(line_color=ACCENT_COLOR)
            st.plotly_chart(fig_line, use_container_width=True)

    with tab2:
        # 5. Mapa Coroplético
        st.subheader("Média Salarial por País de Residência")
        media_pais = df_f.groupby('residencia_iso3')['usd'].mean().reset_index()
        fig_map = px.choropleth(media_pais, locations='residencia_iso3', color='usd',
                                color_continuous_scale='Plasma',
                                title='Salário Médio Mundial (USD)', 
                                template=PLOT_TEMPLATE)
        fig_map.update_layout(height=600)
        st.plotly_chart(fig_map, use_container_width=True)

    with tab3:
        st.subheader("Dados Detalhados")
        st.dataframe(df_f, use_container_width=True)

else:
    st.error("⚠️ Nenhum dado encontrado para os filtros selecionados.")