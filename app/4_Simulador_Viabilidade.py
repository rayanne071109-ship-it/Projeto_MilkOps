import streamlit as st

# Coeficiente já validado no modelo: -16,4996 L/°C.
# Para uma redução positiva de temperatura, o ganho é calculado
# usando o módulo do coeficiente.
COEFICIENTE_LITROS_POR_GRAU = 16.4996
DIAS_ANO = 365

st.title("💰 Simulador de Viabilidade")
st.subheader("Simulador livre de retorno de uma solução de controle térmico")

st.info(
    "Informe manualmente o investimento, a redução estimada de temperatura "
    "e o preço do litro. O cálculo usa o coeficiente validado de 16,4996 L/°C."
)

col1, col2, col3 = st.columns(3)

with col1:
    investimento = st.number_input(
        "Investimento (R$)",
        min_value=0.0,
        value=10000.0,
        step=500.0,
        format="%.2f",
    )

with col2:
    reducao_temp = st.number_input(
        "Redução estimada de temperatura (°C)",
        min_value=0.0,
        value=1.0,
        step=0.1,
        format="%.1f",
    )

with col3:
    preco_litro = st.number_input(
        "Preço do litro (R$)",
        min_value=0.0,
        value=2.50,
        step=0.10,
        format="%.2f",
    )

ganho_litros_dia = reducao_temp * COEFICIENTE_LITROS_POR_GRAU
receita_dia = ganho_litros_dia * preco_litro
receita_mes = receita_dia * 30
receita_ano = receita_dia * DIAS_ANO

if investimento > 0 and receita_mes > 0:
    payback_meses = investimento / receita_mes
    roi_anual = ((receita_ano - investimento) / investimento) * 100
elif investimento == 0:
    payback_meses = 0
    roi_anual = 0
else:
    payback_meses = None
    roi_anual = -100

st.divider()

k1, k2, k3, k4 = st.columns(4)

with k1:
    st.metric("Ganho estimado", f"{ganho_litros_dia:,.2f} L/dia")

with k2:
    st.metric("Receita adicional", f"R$ {receita_dia:,.2f}/dia")

with k3:
    st.metric(
        "Payback",
        "Imediato" if investimento == 0
        else f"{payback_meses:,.1f} meses" if payback_meses is not None
        else "—",
    )

with k4:
    st.metric("ROI anual", "∞" if investimento == 0 else f"{roi_anual:,.1f}%")

st.divider()
st.markdown("### Projeção financeira")

p1, p2, p3 = st.columns(3)

with p1:
    st.metric("Receita adicional mensal", f"R$ {receita_mes:,.2f}")

with p2:
    st.metric("Receita adicional anual", f"R$ {receita_ano:,.2f}")

with p3:
    st.metric(
        "Resultado líquido no 1º ano",
        f"R$ {receita_ano - investimento:,.2f}",
    )

st.caption(
    "Premissas: 30 dias/mês e 365 dias/ano. O simulador é livre e "
    "não depende de pesquisa externa."
)
