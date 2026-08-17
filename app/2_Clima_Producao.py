import streamlit as st
import plotly.express as px
import numpy as np

from dados import carregar_dados


# ============================================================
# CONFIGURAÇÃO
# ============================================================

st.set_page_config(
    page_title="MilkOps - Clima × Produção",
    page_icon="🌡️",
    layout="wide"
)


# ============================================================
# DADOS
# ============================================================

df = carregar_dados().copy()

st.title("🌡️ Clima × Produção")
st.markdown(
    "Análise da relação entre condições térmicas e produção leiteira."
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
# CÁLCULOS
# ============================================================

corr_itu = df_filtrado["itu"].corr(
    df_filtrado["producao_total_litros"]
)

corr_temp = df_filtrado["temp_max_c"].corr(
    df_filtrado["producao_total_litros"]
)

# Valores do modelo calculado no Colab para a base de 2025 completa.
# Atenção: são constantes fixas, calculadas uma única vez sobre o
# ano inteiro — não se recalculam ao mudar o filtro de datas acima.
R2_ITU_COLAB = 0.8922
R2_TEMP_COLAB = 0.8425
COEF_TEMP_COLAB = -16.4996

ITU_LIMITE = 78
TEMP_LIMITE = 32.2

df_acima_temp = df_filtrado[
    df_filtrado["temp_max_c"] >= TEMP_LIMITE
]

df_abaixo_temp = df_filtrado[
    df_filtrado["temp_max_c"] < TEMP_LIMITE
]

dias_acima = len(df_acima_temp)
dias_abaixo = len(df_abaixo_temp)

prod_acima = df_acima_temp["producao_total_litros"].mean()
prod_abaixo = df_abaixo_temp["producao_total_litros"].mean()

# Proteção contra NaN: só calcula a diferença se houver dias
# em ambos os grupos (acima e abaixo do limite) no período filtrado.
if dias_acima > 0 and dias_abaixo > 0:
    diferenca = prod_abaixo - prod_acima
else:
    diferenca = None

# Simulação do Colab: redução de 6 °C.
GANHO_6C_COLAB = 99.00
PROD_SIMULADA_6C_COLAB = 550.18
VOLUME_28_DIAS_COLAB = 2771.93


# ============================================================
# KPIs
# ============================================================

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "🌡️ ITU médio",
        f"{df_filtrado['itu'].mean():.2f}"
    )

with col2:
    st.metric(
        "🌡️ Temperatura média",
        f"{df_filtrado['temp_max_c'].mean():.2f} °C"
    )

with col3:
    st.metric(
        "📊 Correlação ITU × produção",
        f"{corr_itu:.4f}" if not np.isnan(corr_itu) else "—"
    )

with col4:
    st.metric(
        "📈 R² ITU × produção",
        f"{R2_ITU_COLAB:.4f}"
    )


# ============================================================
# ITU × PRODUÇÃO
# ============================================================

st.divider()
st.subheader("🌡️ ITU × produção")

fig_itu = px.scatter(
    df_filtrado,
    x="itu",
    y="producao_total_litros",
    trendline="ols",
    labels={
        "itu": "ITU",
        "producao_total_litros": "Produção (L/dia)"
    },
    hover_data=["data", "temp_max_c"]
)

fig_itu.add_vline(
    x=ITU_LIMITE,
    line_dash="dash",
    annotation_text="Limite ITU = 78",
    annotation_position="top right"
)

fig_itu.update_layout(
    hovermode="closest"
)

st.plotly_chart(
    fig_itu,
    use_container_width=True
)

if not np.isnan(corr_itu):
    texto_corr = f"Correlação calculada na seleção atual: {corr_itu:.4f}. "
else:
    texto_corr = "Correlação indisponível para a seleção atual (dados insuficientes). "

st.caption(
    texto_corr
    + f"R² do modelo calculado no Colab para 2025 completo: {R2_ITU_COLAB:.4f}."
)


# ============================================================
# TEMPERATURA × PRODUÇÃO
# ============================================================

st.subheader("🌡️ Temperatura × produção")

fig_temp = px.scatter(
    df_filtrado,
    x="temp_max_c",
    y="producao_total_litros",
    trendline="ols",
    labels={
        "temp_max_c": "Temperatura máxima (°C)",
        "producao_total_litros": "Produção (L/dia)"
    },
    hover_data=["data", "itu"]
)

fig_temp.add_vline(
    x=TEMP_LIMITE,
    line_dash="dash",
    annotation_text="Limite = 32,2 °C",
    annotation_position="top right"
)

st.plotly_chart(
    fig_temp,
    use_container_width=True
)

col1, col2 = st.columns(2)

with col1:
    st.metric(
        "📉 Correlação temperatura × produção",
        f"{corr_temp:.4f}" if not np.isnan(corr_temp) else "—"
    )

with col2:
    st.metric(
        "📈 R² temperatura × produção",
        f"{R2_TEMP_COLAB:.4f}"
    )

st.info(
    f"Segundo o modelo calculado no Colab sobre a base completa de 2025, "
    f"cada aumento de 1 °C está associado a uma redução estimada de "
    f"{abs(COEF_TEMP_COLAB):.4f} L/dia na produção. Este coeficiente é fixo "
    f"e não se recalcula com o filtro de datas acima."
)


# ============================================================
# IMPACTO ACIMA DE 32,2 °C
# ============================================================

st.divider()
st.subheader("⚠️ Impacto quando a temperatura atinge 32,2 °C ou mais")

if dias_acima == 0:
    st.info(
        "Nenhum dia com temperatura ≥ 32,2 °C no período selecionado. "
        "Amplie o filtro de datas para visualizar este comparativo."
    )
elif dias_abaixo == 0:
    st.info(
        "Todos os dias do período selecionado têm temperatura ≥ 32,2 °C, "
        "portanto não há grupo de comparação abaixo do limite."
    )
else:
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("📅 Dias ≥ 32,2 °C", dias_acima)

    with col2:
        st.metric(
            "🥛 Produção ≥ 32,2 °C",
            f"{prod_acima:.2f} L/dia"
        )

    with col3:
        st.metric(
            "🥛 Produção < 32,2 °C",
            f"{prod_abaixo:.2f} L/dia"
        )

    with col4:
        st.metric(
            "📉 Diferença",
            f"{diferenca:.2f} L/dia"
        )

st.caption(
    "Na base completa de 2025 utilizada no Colab: 28 dias ≥ 32,2 °C, "
    "451,18 L/dia nesses dias, 596,16 L/dia abaixo do limite e diferença "
    "de 144,98 L/dia."
)


# ============================================================
# SIMULAÇÃO -6 °C
# ============================================================

st.divider()
st.subheader("🧪 Simulação: redução de 6 °C")

st.markdown(
    "Resultado reproduzido a partir da simulação calculada no Colab "
    "sobre a base completa de 2025 (não depende do filtro de datas acima)."
)

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "🥛 Produção observada",
        "451,18 L/dia"
    )

with col2:
    st.metric(
        "🥛 Produção simulada",
        f"{PROD_SIMULADA_6C_COLAB:.2f} L/dia",
        delta=f"+{GANHO_6C_COLAB:.2f} L/dia"
    )

with col3:
    st.metric(
        "📦 Ganho em 28 dias",
        f"{VOLUME_28_DIAS_COLAB:,.2f} L".replace(",", "X").replace(".", ",").replace("X", ".")
    )

st.success(
    "Na simulação do Colab, uma redução de 6 °C resulta em um ganho "
    "estimado de 99,00 L/dia, levando a produção de 451,18 para "
    "550,18 L/dia. Em 28 dias, isso representa 2.771,93 litros."
)
