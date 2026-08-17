import math
import streamlit as st
import pandas as pd


# ============================================================
# CONFIGURAÇÃO
# ============================================================

st.set_page_config(
    page_title="MilkOps | Simulador de Viabilidade",
    page_icon="🐄",
    layout="wide",
)


# ============================================================
# CONSTANTES DO MODELO
# ============================================================

# Coeficiente validado no modelo anterior.
# Representa a estimativa de variação de produção associada
# à redução de temperatura utilizada na simulação.
COEFICIENTE_LITROS_POR_GRAU = 16.4996

DIAS_ANO = 365
DIAS_MES_PADRAO = 30

# Referências de pré-dimensionamento
AREA_POR_VACA = 2.50
AREA_POR_VENTILADOR = 75.0
VAZAO_ASPERSOR_REFERENCIA = 300.0
VELOCIDADE_AR_ALVO = 2.5

# Cenários alternativos por percentual produtivo
CENARIOS_PERCENTUAL = {
    "Conservador — 2%": 0.02,
    "Moderado — 5%": 0.05,
    "Referência — 7,28%": 0.0728,
    "Otimista — 10%": 0.10,
}


# ============================================================
# FUNÇÕES
# ============================================================

def moeda(valor):
    if valor is None or not math.isfinite(float(valor)):
        return "—"

    return (
        f"R$ {valor:,.2f}"
        .replace(",", "X")
        .replace(".", ",")
        .replace("X", ".")
    )


def numero(valor, casas=1):
    if valor is None or not math.isfinite(float(valor)):
        return "—"

    return (
        f"{valor:,.{casas}f}"
        .replace(",", "X")
        .replace(".", ",")
        .replace("X", ".")
    )


def percentual(valor, casas=1):
    return f"{numero(valor, casas)}%"


def calcular_payback(investimento, resultado_mensal):

    if investimento <= 0:
        return 0.0

    if resultado_mensal <= 0:
        return float("inf")

    return investimento / resultado_mensal


def formatar_payback(payback):

    if payback is None or not math.isfinite(float(payback)):
        return "Não recupera"

    if payback <= 0:
        return "Imediato"

    return f"{numero(payback, 1)} meses"


def classificacao(payback):

    if payback is None or not math.isfinite(float(payback)):
        return "🔴 Não viável"

    if payback <= 12:
        return "🟢 Alta viabilidade"

    if payback <= 24:
        return "🟡 Viabilidade moderada"

    return "🔴 Baixa viabilidade"


# ============================================================
# ESTILO
# ============================================================

st.markdown(
    """
    <style>

    .milkops-title {
        font-size: 2.3rem;
        font-weight: 700;
        margin-bottom: 0;
    }

    .milkops-subtitle {
        color: #666;
        font-size: 1rem;
        margin-bottom: 1.5rem;
    }

    .decision {
        padding: 1rem;
        border-radius: 12px;
        border: 1px solid #ddd;
        margin: 1rem 0;
    }

    .section-note {
        color: #666;
        font-size: 0.88rem;
    }

    div[data-testid="stMetric"] {
        border: 1px solid #e5e5e5;
        border-radius: 10px;
        padding: 12px;
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# CABEÇALHO
# ============================================================

st.markdown(
    '<div class="milkops-title">🐄 MilkOps</div>',
    unsafe_allow_html=True,
)

st.markdown(
    '<div class="milkops-subtitle">'
    'Simulador de Viabilidade para Climatização de Bovinos Leiteiros'
    '</div>',
    unsafe_allow_html=True,
)

st.info(
    """
    **Objetivo do módulo**

    Avaliar, em uma única página, a relação entre **condições térmicas,
    produção de leite, dimensionamento da climatização, investimento,
    custos operacionais e retorno econômico**.

    Os resultados são estimativas para apoio à decisão e devem ser
    validados com dados reais da propriedade e projeto técnico.
    """
)


# ============================================================
# 1. DADOS DA PROPRIEDADE
# ============================================================

st.header("1. Dados da propriedade")

col1, col2, col3, col4 = st.columns(4)

with col1:

    numero_vacas = st.number_input(
        "Número de vacas",
        min_value=1,
        max_value=500,
        value=29,
        step=1,
    )

with col2:

    producao_atual = st.number_input(
        "Produção atual (L/dia)",
        min_value=1.0,
        max_value=100000.0,
        value=584.0,
        step=1.0,
    )

with col3:

    preco_leite = st.number_input(
        "Preço do leite (R$/L)",
        min_value=0.01,
        max_value=20.0,
        value=2.79,
        step=0.05,
    )

with col4:

    dias_mes = st.number_input(
        "Dias de operação/mês",
        min_value=1,
        max_value=31,
        value=30,
        step=1,
    )

producao_por_vaca = producao_atual / numero_vacas

col1, col2 = st.columns(2)

with col1:

    st.metric(
        "Produção média por vaca",
        f"{numero(producao_por_vaca, 1)} L/dia",
    )

with col2:

    st.metric(
        "Receita atual estimada",
        moeda(producao_atual * preco_leite * dias_mes),
    )


# ============================================================
# 2. SALA DE ESPERA
# ============================================================

st.header("2. Características da sala de espera")

col1, col2, col3 = st.columns(3)

with col1:

    comprimento = st.number_input(
        "Comprimento (m)",
        min_value=1.0,
        max_value=100.0,
        value=12.0,
        step=0.5,
    )

with col2:

    largura = st.number_input(
        "Largura (m)",
        min_value=1.0,
        max_value=100.0,
        value=8.0,
        step=0.5,
    )

with col3:

    altura = st.number_input(
        "Altura livre (m)",
        min_value=2.0,
        max_value=10.0,
        value=3.5,
        step=0.1,
    )

area_sala = comprimento * largura

volume_sala = area_sala * altura

area_por_vaca = area_sala / numero_vacas

col1, col2, col3 = st.columns(3)

with col1:

    st.metric(
        "Área da sala",
        f"{numero(area_sala, 1)} m²",
    )

with col2:

    st.metric(
        "Área disponível/vaca",
        f"{numero(area_por_vaca, 2)} m²",
    )

with col3:

    st.metric(
        "Volume da sala",
        f"{numero(volume_sala, 1)} m³",
    )

if area_por_vaca < AREA_POR_VACA:

    st.warning(
        f"""
        ⚠️ A área disponível é de **{numero(area_por_vaca, 2)} m²/vaca**,
        abaixo da referência de **{numero(AREA_POR_VACA, 2)} m²/vaca**.
        """
    )

else:

    st.success(
        f"""
        ✅ A área disponível de **{numero(area_por_vaca, 2)} m²/vaca**
        está acima da referência utilizada.
        """
    )


# ============================================================
# 3. CLIMA
# ============================================================

st.header("3. Condições ambientais")

col1, col2, col3, col4 = st.columns(4)

with col1:

    temperatura_atual = st.number_input(
        "Temperatura máxima atual (°C)",
        min_value=15.0,
        max_value=50.0,
        value=32.0,
        step=0.5,
    )

with col2:

    umidade = st.number_input(
        "Umidade relativa (%)",
        min_value=10.0,
        max_value=100.0,
        value=65.0,
        step=1.0,
    )

with col3:

    tempo_sala = st.number_input(
        "Tempo médio na sala (min)",
        min_value=1,
        max_value=180,
        value=45,
        step=5,
    )

with col4:

    dias_calor = st.number_input(
        "Dias críticos/mês",
        min_value=1,
        max_value=31,
        value=20,
        step=1,
    )

if temperatura_atual >= 32:

    st.warning(
        "🌡️ Temperatura elevada informada. "
        "O cenário pode apresentar maior necessidade de estratégias "
        "de mitigação do estresse térmico."
    )

elif temperatura_atual >= 28:

    st.info(
        "🌡️ Temperatura moderada/elevada. "
        "Avalie a necessidade de climatização conforme o manejo."
    )

if umidade >= 80:

    st.warning(
        "💧 Umidade relativa elevada. "
        "O desempenho do resfriamento evaporativo deve ser avaliado."
    )


# ============================================================
# 4. MODELO DE PROJEÇÃO PRODUTIVA
# ============================================================

st.header("4. Modelo de projeção produtiva")

st.markdown(
    """
    O MilkOps permite avaliar o retorno por **dois modelos diferentes**.
    Isso evita depender de uma única hipótese.
    """
)

modelo = st.radio(
    "Como deseja estimar o ganho produtivo?",
    [
        "Redução de temperatura",
        "Percentual de aumento produtivo",
    ],
    horizontal=True,
)

st.divider()


# ============================================================
# MODELO 1 — TEMPERATURA
# ============================================================

if modelo == "Redução de temperatura":

    st.subheader("🌡️ Modelo baseado em redução de temperatura")

    st.caption(
        f"""
        Coeficiente utilizado: **{numero(COEFICIENTE_LITROS_POR_GRAU, 4)} L/°C**.

        O coeficiente é utilizado como premissa do modelo de simulação.
        Não representa garantia de ganho produtivo.
        """
    )

    col1, col2 = st.columns(2)

    with col1:

        reducao_temperatura = st.number_input(
            "Redução estimada de temperatura (°C)",
            min_value=0.0,
            max_value=15.0,
            value=2.0,
            step=0.1,
        )

    with col2:

        temperatura_projetada = (
            temperatura_atual - reducao_temperatura
        )

        st.metric(
            "Temperatura projetada",
            f"{numero(temperatura_projetada, 1)} °C",
        )

    ganho_litros_dia = (
        reducao_temperatura
        * COEFICIENTE_LITROS_POR_GRAU
    )

    tipo_modelo = (
        f"Redução de {numero(reducao_temperatura, 1)} °C"
    )


# ============================================================
# MODELO 2 — PERCENTUAL
# ============================================================

else:

    st.subheader("📈 Modelo baseado em aumento percentual")

    cenario_percentual = st.selectbox(
        "Cenário produtivo",
        list(CENARIOS_PERCENTUAL.keys()),
    )

    ganho_percentual = CENARIOS_PERCENTUAL[
        cenario_percentual
    ]

    ganho_litros_dia = (
        producao_atual * ganho_percentual
    )

    reducao_temperatura = None

    tipo_modelo = cenario_percentual


# ============================================================
# PRODUÇÃO PROJETADA
# ============================================================

producao_projetada = (
    producao_atual
    + ganho_litros_dia
)

aumento_percentual_real = (
    ganho_litros_dia / producao_atual * 100
    if producao_atual > 0
    else 0
)

receita_adicional_dia = (
    ganho_litros_dia * preco_leite
)

receita_adicional_mes = (
    receita_adicional_dia * dias_mes
)

receita_adicional_ano = (
    receita_adicional_dia * DIAS_ANO
)


# ============================================================
# RESUMO PRODUTIVO
# ============================================================

st.subheader("Resultado da projeção")

col1, col2, col3, col4 = st.columns(4)

with col1:

    st.metric(
        "Produção atual",
        f"{numero(producao_atual, 1)} L/dia",
    )

with col2:

    st.metric(
        "Ganho estimado",
        f"{numero(ganho_litros_dia, 1)} L/dia",
    )

with col3:

    st.metric(
        "Produção projetada",
        f"{numero(producao_projetada, 1)} L/dia",
    )

with col4:

    st.metric(
        "Aumento estimado",
        percentual(aumento_percentual_real, 2),
    )


# ============================================================
# 5. SOMBREAMENTO
# ============================================================

st.header("5. Dimensionamento do sombreamento")

col1, col2, col3 = st.columns(3)

with col1:

    percentual_sombra = st.selectbox(
        "Sombreamento do sombrite",
        [80, 90],
        format_func=lambda x: f"{x}%",
    )

with col2:

    margem_sombrite = st.slider(
        "Margem para instalação (%)",
        min_value=0,
        max_value=30,
        value=10,
        step=5,
    )

with col3:

    preco_sombrite_m2 = st.number_input(
        "Preço do sombrite (R$/m²)",
        min_value=0.0,
        max_value=100.0,
        value=5.00,
        step=0.50,
    )

area_sombrite = (
    area_sala
    * (1 + margem_sombrite / 100)
)

custo_sombrite = (
    area_sombrite
    * preco_sombrite_m2
)

col1, col2 = st.columns(2)

with col1:

    st.metric(
        "Área de sombrite",
        f"{numero(area_sombrite, 1)} m²",
    )

with col2:

    st.metric(
        "Investimento no sombrite",
        moeda(custo_sombrite),
    )


# ============================================================
# 6. VENTILAÇÃO
# ============================================================

st.header("6. Dimensionamento da ventilação")

ventiladores_calculados = math.ceil(
    area_sala / AREA_POR_VENTILADOR
)

col1, col2, col3 = st.columns(3)

with col1:

    st.metric(
        "Ventiladores recomendados",
        ventiladores_calculados,
    )

with col2:

    preco_ventilador = st.number_input(
        "Preço/ventilador (R$)",
        min_value=0.0,
        max_value=30000.0,
        value=1800.0,
        step=100.0,
    )

with col3:

    potencia_ventilador = st.number_input(
        "Potência/ventilador (kW)",
        min_value=0.05,
        max_value=10.0,
        value=0.75,
        step=0.05,
    )

custo_ventiladores = (
    ventiladores_calculados
    * preco_ventilador
)


# ============================================================
# 7. ASPERSÃO
# ============================================================

st.header("7. Dimensionamento da aspersão")

col1, col2, col3 = st.columns(3)

with col1:

    area_atendida_aspersor = st.number_input(
        "Área por aspersor (m²)",
        min_value=1.0,
        max_value=100.0,
        value=16.0,
        step=1.0,
    )

with col2:

    vazao_aspersor = st.number_input(
        "Vazão/aspersor (L/h)",
        min_value=50.0,
        max_value=1000.0,
        value=VAZAO_ASPERSOR_REFERENCIA,
        step=25.0,
    )

with col3:

    preco_aspersor = st.number_input(
        "Preço/aspersor (R$)",
        min_value=0.0,
        max_value=1000.0,
        value=60.0,
        step=5.0,
    )

numero_aspersores = math.ceil(
    area_sala / area_atendida_aspersor
)

vazao_total_aspersores = (
    numero_aspersores
    * vazao_aspersor
)

custo_aspersores = (
    numero_aspersores
    * preco_aspersor
)

col1, col2 = st.columns(2)

with col1:

    st.metric(
        "Aspersores",
        numero_aspersores,
    )

with col2:

    st.metric(
        "Vazão total",
        f"{numero(vazao_total_aspersores, 0)} L/h",
    )


# ============================================================
# 8. SISTEMA HIDRÁULICO
# ============================================================

st.header("8. Sistema hidráulico")

col1, col2, col3 = st.columns(3)

with col1:

    preco_bomba = st.number_input(
        "Bomba + pressurização (R$)",
        min_value=0.0,
        max_value=20000.0,
        value=1200.0,
        step=100.0,
    )

with col2:

    custo_tubulacao = st.number_input(
        "Tubulação + conexões (R$)",
        min_value=0.0,
        max_value=30000.0,
        value=1000.0,
        step=100.0,
    )

with col3:

    custo_controle = st.number_input(
        "Controle/temporizador (R$)",
        min_value=0.0,
        max_value=10000.0,
        value=500.0,
        step=50.0,
    )


# ============================================================
# 9. FUNCIONAMENTO
# ============================================================

st.header("9. Funcionamento do sistema")

col1, col2, col3, col4 = st.columns(4)

with col1:

    horas_ventiladores = st.number_input(
        "Horas/dia — ventiladores",
        min_value=0.0,
        max_value=24.0,
        value=6.0,
        step=0.5,
    )

with col2:

    minutos_aspersao_hora = st.number_input(
        "Minutos de aspersão/hora",
        min_value=0.0,
        max_value=60.0,
        value=15.0,
        step=5.0,
    )

with col3:

    horas_aspersao = st.number_input(
        "Horas/dia — aspersão",
        min_value=0.0,
        max_value=24.0,
        value=4.0,
        step=0.5,
    )

with col4:

    tarifa_energia = st.number_input(
        "Energia (R$/kWh)",
        min_value=0.0,
        max_value=5.0,
        value=0.95,
        step=0.05,
    )


# ============================================================
# 10. ÁGUA
# ============================================================

fracao_aspersao = (
    minutos_aspersao_hora / 60
)

agua_hora = (
    vazao_total_aspersores
    * fracao_aspersao
)

agua_dia = (
    agua_hora
    * horas_aspersao
)

agua_mes = (
    agua_dia
    * dias_mes
)

col1, col2, col3 = st.columns(3)

with col1:

    st.metric(
        "Água/dia",
        f"{numero(agua_dia, 0)} L",
    )

with col2:

    st.metric(
        "Água/mês",
        f"{numero(agua_mes / 1000, 1)} m³",
    )

with col3:

    custo_agua_m3 = st.number_input(
        "Água (R$/m³)",
        min_value=0.0,
        max_value=50.0,
        value=5.00,
        step=0.50,
    )

custo_agua_mes = (
    agua_mes / 1000
    * custo_agua_m3
)


# ============================================================
# 11. ENERGIA
# ============================================================

st.header("10. Consumo de energia")

potencia_bomba = st.number_input(
    "Potência da bomba (kW)",
    min_value=0.05,
    max_value=10.0,
    value=1.0,
    step=0.05,
)

energia_ventiladores_dia = (
    ventiladores_calculados
    * potencia_ventilador
    * horas_ventiladores
)

energia_bomba_dia = (
    potencia_bomba
    * horas_aspersao
)

energia_total_dia = (
    energia_ventiladores_dia
    + energia_bomba_dia
)

energia_total_mes = (
    energia_total_dia
    * dias_mes
)

custo_energia_mes = (
    energia_total_mes
    * tarifa_energia
)

col1, col2 = st.columns(2)

with col1:

    st.metric(
        "Energia/mês",
        f"{numero(energia_total_mes, 1)} kWh",
    )

with col2:

    st.metric(
        "Custo energia/mês",
        moeda(custo_energia_mes),
    )


# ============================================================
# 12. ESTRUTURA
# ============================================================

st.header("11. Estrutura e instalação")

col1, col2, col3 = st.columns(3)

with col1:

    custo_estrutura = st.number_input(
        "Estrutura (R$)",
        min_value=0.0,
        max_value=100000.0,
        value=2500.0,
        step=100.0,
    )

with col2:

    custo_instalacao = st.number_input(
        "Instalação (R$)",
        min_value=0.0,
        max_value=100000.0,
        value=1500.0,
        step=100.0,
    )

with col3:

    manutencao_anual_pct = st.number_input(
        "Manutenção anual (% investimento)",
        min_value=0.0,
        max_value=30.0,
        value=5.0,
        step=1.0,
    )


# ============================================================
# 13. INVESTIMENTO
# ============================================================

st.header("12. Investimento")

investimento_total = (
    custo_sombrite
    + custo_ventiladores
    + custo_aspersores
    + preco_bomba
    + custo_tubulacao
    + custo_controle
    + custo_estrutura
    + custo_instalacao
)

orcamento = pd.DataFrame(
    {
        "Componente": [
            "Sombrite",
            "Ventiladores",
            "Aspersores",
            "Bomba",
            "Tubulação",
            "Controle",
            "Estrutura",
            "Instalação",
        ],
        "Valor (R$)": [
            custo_sombrite,
            custo_ventiladores,
            custo_aspersores,
            preco_bomba,
            custo_tubulacao,
            custo_controle,
            custo_estrutura,
            custo_instalacao,
        ],
    }
)

orcamento_visual = orcamento.copy()

orcamento_visual["Valor (R$)"] = (
    orcamento_visual["Valor (R$)"]
    .map(moeda)
)

st.dataframe(
    orcamento_visual,
    use_container_width=True,
    hide_index=True,
)

st.success(
    f"💰 **Investimento total estimado: {moeda(investimento_total)}**"
)


# ============================================================
# 14. CUSTOS OPERACIONAIS
# ============================================================

st.header("13. Custos operacionais")

custo_operacional_mes = (
    custo_energia_mes
    + custo_agua_mes
)

custo_operacional_ano = (
    custo_operacional_mes
    * 12
)

manutencao_anual = (
    investimento_total
    * manutencao_anual_pct
    / 100
)

col1, col2, col3 = st.columns(3)

with col1:

    st.metric(
        "Energia/mês",
        moeda(custo_energia_mes),
    )

with col2:

    st.metric(
        "Água/mês",
        moeda(custo_agua_mes),
    )

with col3:

    st.metric(
        "Operação total/mês",
        moeda(custo_operacional_mes),
    )


# ============================================================
# 15. VIABILIDADE
# ============================================================

st.header("14. Viabilidade econômica")

resultado_liquido_mes = (
    receita_adicional_mes
    - custo_operacional_mes
)

resultado_liquido_ano = (
    receita_adicional_ano
    - custo_operacional_ano
    - manutencao_anual
)

payback_meses = calcular_payback(
    investimento_total,
    resultado_liquido_mes,
)

roi_anual = (
    resultado_liquido_ano
    / investimento_total
    * 100
    if investimento_total > 0
    else 0
)

resultado = classificacao(
    payback_meses
)


# ============================================================
# RESUMO EXECUTIVO
# ============================================================

st.subheader("📊 Resultado executivo")

col1, col2, col3, col4 = st.columns(4)

with col1:

    st.metric(
        "Ganho produtivo",
        f"{numero(ganho_litros_dia, 1)} L/dia",
    )

with col2:

    st.metric(
        "Receita adicional",
        moeda(receita_adicional_mes) + "/mês",
    )

with col3:

    st.metric(
        "Payback",
        formatar_payback(payback_meses),
    )

with col4:

    st.metric(
        "ROI anual",
        percentual(roi_anual, 1),
    )


# ============================================================
# DIAGNÓSTICO
# ============================================================

if "Alta" in resultado:

    st.success(
        f"""
        ## {resultado}

        O cenário **{tipo_modelo}** apresenta retorno estimado
        em **{formatar_payback(payback_meses)}**.

        O modelo projeta aproximadamente
        **{numero(ganho_litros_dia, 1)} L/dia** de produção adicional,
        antes da consideração dos custos operacionais.
        """
    )

elif "moderada" in resultado:

    st.warning(
        f"""
        ## {resultado}

        O cenário **{tipo_modelo}** apresenta payback estimado de
        **{formatar_payback(payback_meses)}**.

        Recomenda-se comparar o resultado com cenários de menor
        investimento e diferentes níveis de ganho produtivo.
        """
    )

else:

    st.error(
        f"""
        ## {resultado}

        Com os parâmetros informados, a receita adicional não é
        suficiente para gerar um retorno favorável sobre o investimento.

        Teste outros cenários de temperatura, produção, investimento,
        preço do leite e custos operacionais.
        """
    )


# ============================================================
# 16. PROJEÇÃO FINANCEIRA
# ============================================================

st.header("15. Projeção financeira")

col1, col2, col3 = st.columns(3)

with col1:

    st.metric(
        "Receita adicional/dia",
        moeda(receita_adicional_dia),
    )

with col2:

    st.metric(
        "Receita adicional/mês",
        moeda(receita_adicional_mes),
    )

with col3:

    st.metric(
        "Receita adicional/ano",
        moeda(receita_adicional_ano),
    )

col1, col2, col3 = st.columns(3)

with col1:

    st.metric(
        "Resultado líquido/mês",
        moeda(resultado_liquido_mes),
    )

with col2:

    st.metric(
        "Resultado líquido/ano",
        moeda(resultado_liquido_ano),
    )

with col3:

    st.metric(
        "Manutenção anual",
        moeda(manutencao_anual),
    )


# ============================================================
# 17. CENÁRIOS ALTERNATIVOS
# ============================================================

st.header("16. Análise de cenários")

cenarios = []

for nome, percentual_cenario in CENARIOS_PERCENTUAL.items():

    ganho = (
        producao_atual
        * percentual_cenario
    )

    receita_dia = (
        ganho
        * preco_leite
    )

    receita_mes = (
        receita_dia
        * dias_mes
    )

    receita_ano = (
        receita_dia
        * DIAS_ANO
    )

    resultado_mes = (
        receita_mes
        - custo_operacional_mes
    )

    resultado_ano = (
        receita_ano
        - custo_operacional_ano
        - manutencao_anual
    )

    payback = calcular_payback(
        investimento_total,
        resultado_mes,
    )

    roi = (
        resultado_ano
        / investimento_total
        * 100
        if investimento_total > 0
        else 0
    )

    cenarios.append(
        {
            "Cenário": nome,
            "Ganho L/dia": ganho,
            "Receita adicional/mês": receita_mes,
            "Resultado líquido/mês": resultado_mes,
            "Payback meses": payback,
            "ROI anual": roi,
        }
    )

df_cenarios = pd.DataFrame(cenarios)

df_visual = df_cenarios.copy()

df_visual["Ganho L/dia"] = (
    df_visual["Ganho L/dia"]
    .map(lambda x: numero(x, 1))
)

df_visual["Receita adicional/mês"] = (
    df_visual["Receita adicional/mês"]
    .map(moeda)
)

df_visual["Resultado líquido/mês"] = (
    df_visual["Resultado líquido/mês"]
    .map(moeda)
)

df_visual["Payback meses"] = (
    df_visual["Payback meses"]
    .map(formatar_payback)
)

df_visual["ROI anual"] = (
    df_visual["ROI anual"]
    .map(lambda x: percentual(x, 1))
)

st.dataframe(
    df_visual,
    use_container_width=True,
    hide_index=True,
)

st.subheader("Payback por cenário")

df_grafico = df_cenarios[
    ["Cenário", "Payback meses"]
].copy()

df_grafico["Payback meses"] = (
    df_grafico["Payback meses"]
    .replace([float("inf"), -float("inf")], None)
)

df_grafico = df_grafico.dropna()

if not df_grafico.empty:

    st.bar_chart(
        df_grafico.set_index("Cenário")
    )


# ============================================================
# 18. RESUMO TÉCNICO
# ============================================================

st.header("17. Resumo técnico")

resumo_tecnico = pd.DataFrame(
    {
        "Indicador": [
            "Número de vacas",
            "Produção atual",
            "Produção/vaca",
            "Temperatura máxima",
            "Umidade",
            "Área da sala",
            "Área/vaca",
            "Ventiladores",
            "Aspersores",
            "Área de sombrite",
            "Água/dia",
            "Água/mês",
            "Energia/mês",
            "Investimento",
            "Modelo produtivo",
            "Ganho estimado",
            "Produção projetada",
            "Receita adicional/mês",
            "Custo operacional/mês",
            "Payback",
            "ROI anual",
            "Classificação",
        ],
        "Resultado": [
            numero_vacas,
            f"{numero(producao_atual, 1)} L/dia",
            f"{numero(producao_por_vaca, 1)} L/vaca/dia",
            f"{numero(temperatura_atual, 1)} °C",
            f"{numero(umidade, 0)}%",
            f"{numero(area_sala, 1)} m²",
            f"{numero(area_por_vaca, 2)} m²/vaca",
            ventiladores_calculados,
            numero_aspersores,
            f"{numero(area_sombrite, 1)} m²",
            f"{numero(agua_dia, 0)} L",
            f"{numero(agua_mes / 1000, 1)} m³",
            f"{numero(energia_total_mes, 1)} kWh",
            moeda(investimento_total),
            tipo_modelo,
            f"{numero(ganho_litros_dia, 1)} L/dia",
            f"{numero(producao_projetada, 1)} L/dia",
            moeda(receita_adicional_mes),
            moeda(custo_operacional_mes),
            formatar_payback(payback_meses),
            percentual(roi_anual, 1),
            resultado,
        ],
    }
)

st.dataframe(
    resumo_tecnico,
    use_container_width=True,
    hide_index=True,
)


# ============================================================
# 19. ALERTAS
# ============================================================

st.header("18. Alertas para decisão")

alertas = []

if area_por_vaca < AREA_POR_VACA:
    alertas.append(
        "Área por vaca abaixo da referência utilizada."
    )

if temperatura_atual >= 32:
    alertas.append(
        "Temperatura elevada informada."
    )

if umidade >= 80:
    alertas.append(
        "Umidade relativa elevada."
    )

if custo_operacional_mes > receita_adicional_mes:
    alertas.append(
        "Custos operacionais superiores à receita adicional."
    )

if payback_meses > 24:
    alertas.append(
        "Payback superior a 24 meses."
    )

if agua_mes > 100000:
    alertas.append(
        "Consumo mensal de água elevado."
    )

if not alertas:

    st.success(
        "✅ Nenhum alerta crítico identificado."
    )

else:

    for alerta in alertas:
        st.warning(f"⚠️ {alerta}")


# ============================================================
# 20. METODOLOGIA
# ============================================================

st.header("19. Metodologia e premissas")

with st.expander("📚 Ver metodologia"):

    st.markdown(
        f"""
        ### Modelo de temperatura

        O ganho produtivo estimado é calculado por:

        **Ganho = redução de temperatura × {COEFICIENTE_LITROS_POR_GRAU} L/°C**

        O coeficiente de **{COEFICIENTE_LITROS_POR_GRAU} L/°C**
        é uma premissa do modelo utilizado nesta aplicação.

        Ele não representa garantia de aumento da produção de uma
        propriedade específica.

        ### Modelo percentual

        O ganho é calculado como percentual da produção atual.

        ### Ventilação

        O pré-dimensionamento utiliza aproximadamente 1 ventilador
        para cada 75 m².

        ### Aspersão

        O número de aspersores é estimado pela área atendida por unidade
        e a vazão total é calculada pela soma das vazões individuais.

        ### Água

        Consumo = vazão × tempo de funcionamento.

        ### Energia

        Consumo = potência × tempo de funcionamento.

        ### Payback

        Payback = investimento ÷ resultado líquido mensal.

        ### ROI

        ROI anual =
        resultado líquido anual ÷ investimento × 100.

        ### Importante

        O MilkOps é uma ferramenta de **pré-dimensionamento e apoio
        à decisão**.

        O resultado não substitui projeto técnico, avaliação hidráulica,
        elétrica, estrutural, análise climática local ou acompanhamento
        de profissional habilitado.
        """
    )


# ============================================================
# 21. EXPORTAÇÃO
# ============================================================

st.header("20. Exportação dos resultados")

col1, col2 = st.columns(2)

with col1:

    st.download_button(
        "⬇️ Baixar resumo técnico CSV",
        data=resumo_tecnico.to_csv(
            index=False
        ).encode("utf-8-sig"),
        file_name="milkops_resumo_tecnico.csv",
        mime="text/csv",
    )

with col2:

    st.download_button(
        "⬇️ Baixar cenários CSV",
        data=df_cenarios.to_csv(
            index=False
        ).encode("utf-8-sig"),
        file_name="milkops_cenarios.csv",
        mime="text/csv",
    )


# ============================================================
# RODAPÉ
# ============================================================

st.divider()

st.caption(
    "MilkOps • Simulador de Viabilidade • "
    "Apoio à decisão em propriedades leiteiras"
)
