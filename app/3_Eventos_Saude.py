import streamlit as st
import plotly.express as px

from dados import carregar_dados

st.set_page_config(
    page_title="MilkOps - Eventos de saúde",
    page_icon="🩺",
    layout="wide"
)

df = carregar_dados().copy()

st.title("🩺 Eventos de saúde")
st.markdown(
    "Acompanhamento dos eventos de saúde registrados na base e sua relação "
    "com as condições térmicas."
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

if df_filtrado.empty:
    st.warning("Nenhum dado encontrado para o período selecionado.")
    st.stop()

# ============================================================
# KPIs
# ============================================================

total_eventos = df_filtrado["evento_saude"].sum()
dias_com_evento = (df_filtrado["evento_saude"] > 0).sum()
dias_analisados = len(df_filtrado)
media_eventos_dia = df_filtrado["evento_saude"].mean()

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("🩺 Total de eventos", int(total_eventos))

with col2:
    st.metric("📅 Dias com eventos", int(dias_com_evento))

with col3:
    st.metric("📊 Média de eventos/dia", f"{media_eventos_dia:.2f}")

with col4:
    st.metric(
        "🌡️ Temperatura média",
        f"{df_filtrado['temp_max_c'].mean():.2f} °C"
    )

# ============================================================
# EVENTOS AO LONGO DO TEMPO
# ============================================================

st.divider()
st.subheader("📈 Eventos de saúde ao longo do tempo")

fig_eventos = px.line(
    df_filtrado,
    x="data",
    y="evento_saude",
    markers=True,
    labels={
        "data": "Data",
        "evento_saude": "Eventos de saúde"
    }
)

fig_eventos.update_layout(
    hovermode="x unified"
)

st.plotly_chart(
    fig_eventos,
    use_container_width=True
)

# ============================================================
# EVENTOS × TEMPERATURA
# ============================================================

st.subheader("🌡️ Eventos de saúde × temperatura")

fig_temp = px.scatter(
    df_filtrado,
    x="temp_max_c",
    y="evento_saude",
    trendline="ols",
    labels={
        "temp_max_c": "Temperatura máxima (°C)",
        "evento_saude": "Eventos de saúde"
    },
    hover_data=["data", "itu"]
)

fig_temp.add_vline(
    x=32.2,
    line_dash="dash",
    annotation_text="Limite = 32,2 °C",
    annotation_position="top right"
)

st.plotly_chart(
    fig_temp,
    use_container_width=True
)

# ============================================================
# COMPARAÇÃO POR LIMIAR TÉRMICO
# ============================================================

st.divider()
st.subheader("⚠️ Eventos em dias de maior temperatura")

df_acima = df_filtrado[df_filtrado["temp_max_c"] >= 32.2]
df_abaixo = df_filtrado[df_filtrado["temp_max_c"] < 32.2]

if df_acima.empty or df_abaixo.empty:
    st.info(
        "Não há dados suficientes nos dois grupos para realizar a "
        "comparação entre dias abaixo e acima de 32,2 °C."
    )
else:
    media_acima = df_acima["evento_saude"].mean()
    media_abaixo = df_abaixo["evento_saude"].mean()

    c1, c2, c3 = st.columns(3)

    with c1:
        st.metric(
            "🩺 Média ≥ 32,2 °C",
            f"{media_acima:.2f} eventos/dia"
        )

    with c2:
        st.metric(
            "🩺 Média < 32,2 °C",
            f"{media_abaixo:.2f} eventos/dia"
        )

    with c3:
        diferenca = media_acima - media_abaixo
        st.metric(
            "📊 Diferença",
            f"{diferenca:+.2f} eventos/dia"
        )

st.caption(
    "A variável evento_saude é utilizada conforme registrada na base. "
    "Esta página não cria categorias de doenças ou causas que não estejam "
    "presentes nos dados."
)
