import streamlit as st
import runpy
from pathlib import Path

st.set_page_config(
    page_title="MilkOps",
    page_icon="🐄",
    layout="wide"
)

st.sidebar.title("🐄 MilkOps")

pagina = st.sidebar.radio(
    "Navegação",
    [
        "🏠 Home",
        "📊 Visão Executiva",
        "🌡️ Clima × Produção",
        "🩺 Eventos de saúde",
        "💰 Simulador de Viabilidade"
    ]
)

base_dir = Path(__file__).parent

if pagina == "🏠 Home":
    st.title("🐄 MilkOps")
    st.subheader("Sistema de análise da produção leiteira")

    st.markdown(
        """
        ### Bem-vindo ao MilkOps!

        Aplicação desenvolvida para análise de:

        - 🥛 Produção leiteira
        - 🌡️ Condições climáticas
        - 🐄 Desempenho do rebanho
        - 🩺 Eventos de saúde
        - 📊 Impacto do estresse térmico
        - 💰 Viabilidade de soluções de controle térmico

        Use o menu lateral para navegar pelas análises.
        """
    )

    st.info("Selecione uma análise no menu lateral para começar.")

elif pagina == "📊 Visão Executiva":
    arquivo = base_dir / "1_Visao_Executiva_ponto4.py"

    if arquivo.exists():
        runpy.run_path(str(arquivo), run_name="__main__")
    else:
        st.error(
            "Arquivo '1_Visao_Executiva_ponto4.py' não encontrado. "
            "Coloque esse arquivo na mesma pasta do app.py."
        )

elif pagina == "🌡️ Clima × Produção":
    arquivo = base_dir / "2_Clima_Producao.py"

    if arquivo.exists():
        runpy.run_path(str(arquivo), run_name="__main__")
    else:
        st.error(
            "Arquivo '2_Clima_Producao.py' não encontrado. "
            "Coloque esse arquivo na mesma pasta do app.py."
        )

elif pagina == "🩺 Eventos de saúde":
    arquivo = base_dir / "3_Eventos_Saude.py"

    if arquivo.exists():
        runpy.run_path(str(arquivo), run_name="__main__")
    else:
        st.error(
            "Arquivo '3_Eventos_Saude.py' não encontrado. "
            "Coloque esse arquivo na mesma pasta do app.py."
        )

elif pagina == "💰 Simulador de Viabilidade":
    arquivo = base_dir / "4_Simulador_Viabilidade.py"

    if arquivo.exists():
        runpy.run_path(str(arquivo), run_name="__main__")
    else:
        st.error(
            "Arquivo '4_Simulador_Viabilidade.py' não encontrado. "
            "Coloque esse arquivo na mesma pasta do app.py."
        )
