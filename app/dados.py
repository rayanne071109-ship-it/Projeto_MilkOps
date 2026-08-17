from pathlib import Path
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "dados_producao_leite_sintetico.csv"


def carregar_dados():
    df = pd.read_csv(DATA_PATH)

    df["data"] = pd.to_datetime(df["data"])

    return df
