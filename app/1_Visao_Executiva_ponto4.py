import streamlit as st
import plotly.express as px

from dados import carregar_dados
from analise import calcular_kpis


# ============================================================
# CONFIGURAÇÃO
# ============================================================

st.set_page_config(
    page_title="MilkOps - Visão Executiva",
    page_icon="🐄",
    layout="wide"
)


# ============================================================
# DADOS
# ============================================================

df = carregar_dados()


# ============================================================
# TÍTULO
# ============================================================

st.title("📊 Visão Executiva")
st.markdown(
    "Resumo dos principais indicadores da produção leiteira em 2025."
)


# ============================================================
# FILTRO DE DATA
# ============================================================

st.sidebar.header("🔎 Filtros")

data_inicio = st.sidebar.date_input(
    "Data inicial",
    value=df["data"].min().date(),
    min_value=df["data"].min().date(),
    max_value=df["data"].max().date()
)

data_fim = st.sidebar.date_input(
    "Data final",
    value=df["data"].max().date(),
    min_value=df["data"].min().date(),
    max_value=df["data"].max().date()
)

# Validação: impede filtro invertido (data_inicio > data_fim),
# que geraria um dataframe vazio e KPIs "nan" na tela.
if data_inicio > data_fim:
    st.error(
        "⚠️ A data inicial não pode ser posterior à data final. "
        "Ajuste o filtro na barra lateral."
    )
    st.stop()

df_filtrado = df[
    (df["data"].dt.date >= data_inicio)
    & (df["data"].dt.date <= data_fim)
].copy()

# Validação: filtro válido mas sem nenhum dado no período.
if df_filtrado.empty:
    st.warning("Nenhum dado encontrado para o período selecionado.")
    st.stop()


# ============================================================
# KPIs
# ============================================================

# Fonte única de verdade: os KPIs vêm de calcular_kpis(),
# aplicado sobre o dataframe já filtrado pelo período escolhido.
kpis = calcular_kpis(df_filtrado)

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "🥛 Produção média",
        f"{kpis['producao_media']:.2f} L/dia"
    )

with col2:
    st.metric(
        "🐄 Produção por vaca",
        f"{kpis['producao_media_vaca']:.2f} L"
    )

with col3:
    st.metric(
        "🌡️ ITU médio",
        f"{kpis['itu_medio']:.2f}"
    )


col4, col5, col6 = st.columns(3)

with col4:
    st.metric(
        "🌡️ Temperatura máxima média",
        f"{kpis['temperatura_max_media']:.2f} °C"
    )

with col5:
    st.metric(
        "🩺 Eventos de saúde",
        int(kpis['eventos_saude'])
    )

with col6:
    st.metric(
        "📅 Dias analisados",
        kpis['dias_analisados']
    )


# ============================================================
# PRODUÇÃO DIÁRIA
# ============================================================

st.divider()

st.subheader("📈 Produção diária")

# Média do período selecionado.
# Com o filtro padrão de 2025, este valor corresponde à média anual.
media_producao_periodo = df_filtrado["producao_total_litros"].mean()

# Diferença de cada dia em relação à média.
df_filtrado["diferenca_media"] = (
    df_filtrado["producao_total_litros"] - media_producao_periodo
)

fig = px.line(
    df_filtrado,
    x="data",
    y="producao_total_litros",
    custom_data=["diferenca_media"],
    labels={
        "data": "Data",
        "producao_total_litros": "Produção (L/dia)"
    }
)

# Linha de referência da produção média.
fig.add_hline(
    y=media_producao_periodo,
    line_dash="dash",
    annotation_text=f"Média: {media_producao_periodo:.2f} L/dia",
    annotation_position="top left"
)

# Tooltip mais informativo.
fig.update_traces(
    hovertemplate=(
        "<b>Data:</b> %{x|%d/%m/%Y}<br>"
        "<b>Produção:</b> %{y:.2f} L/dia<br>"
        "<b>Diferença da média:</b> %{customdata[0]:+.2f} L/dia"
        "<extra></extra>"
    )
)

fig.update_layout(
    hovermode="x unified"
)

st.plotly_chart(
    fig,
    use_container_width=True
)


# ============================================================
# PRODUÇÃO MENSAL
# ============================================================

df_filtrado["mes"] = df_filtrado["data"].dt.month

producao_mensal = (
    df_filtrado
    .groupby("mes")["producao_total_litros"]
    .mean()
    .reset_index()
)

producao_mensal["mes_nome"] = producao_mensal["mes"].map({
    1: "Jan",
    2: "Fev",
    3: "Mar",
    4: "Abr",
    5: "Mai",
    6: "Jun",
    7: "Jul",
    8: "Ago",
    9: "Set",
    10: "Out",
    11: "Nov",
    12: "Dez"
})


st.subheader("📅 Produção média mensal")

fig_mes = px.bar(
    producao_mensal,
    x="mes_nome",
    y="producao_total_litros",
    labels={
        "mes_nome": "Mês",
        "producao_total_litros": "Produção média (L/dia)"
    }
)

st.plotly_chart(
    fig_mes,
    use_container_width=True
)


# ============================================================
# TEMPERATURA × PRODUÇÃO
# ============================================================

st.subheader("🌡️ Temperatura × produção")

fig_temp = px.scatter(
    df_filtrado,
    x="temp_max_c",
    y="producao_total_litros",
    labels={
        "temp_max_c": "Temperatura máxima (°C)",
        "producao_total_litros": "Produção (L/dia)"
    },
    hover_data=[
        "data",
        "itu"
    ]
)

st.plotly_chart(
    fig_temp,
    use_container_width=True
)
