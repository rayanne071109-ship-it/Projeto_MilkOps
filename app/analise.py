import pandas as pd


def calcular_kpis(df):

    kpis = {
        "dias_analisados": len(df),

        "producao_media": df[
            "producao_total_litros"
        ].mean(),

        "producao_media_vaca": df[
            "producao_media_vaca_litros"
        ].mean(),

        "itu_medio": df[
            "itu"
        ].mean(),

        "temperatura_max_media": df[
            "temp_max_c"
        ].mean(),

        "umidade_media": df[
            "umidade_pct"
        ].mean(),

        "eventos_saude": df[
            "evento_saude"
        ].sum(),
    }

    return kpis
