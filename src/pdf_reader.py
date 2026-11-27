# Importando Bibliotecas e Colunas

import re
from pathlib import Path

import pandas as pd
import pdfplumber


COLUNAS = [
    "REGISTRO",
    "MEDICAMENTO",
    "APRESENTAÇÃO",
    "FORMA FARM",
    "QTD",
    "HIST"
]

PADRAO_REGISTRO = r"\d\.\d{4}\.\d{4}\.\d{3}-\d"

# Verificando Existencia do Arquivo PDF
def validar_arquivo_pdf(caminho_pdf):
    """Valida o arquivo PDF informado pelo usuário."""

    caminho_pdf = Path(caminho_pdf)

    if not caminho_pdf.exists():
        raise FileNotFoundError(
            "O arquivo informado não foi encontrado."
        )

    if not caminho_pdf.is_file():
        raise ValueError(
            "O caminho informado não corresponde a um arquivo."
        )

    if caminho_pdf.suffix.lower() != ".pdf":
        raise ValueError(
            "Selecione um arquivo no formato PDF."
        )

    return caminho_pdf

# Extraindo Registros
def extrair_registros(caminho_pdf):
    """Extrai os registros de medicamentos do PDF."""

    linhas = []
    linhas_descartadas = []

    with pdfplumber.open(caminho_pdf) as pdf:

        for pagina in pdf.pages:

            tabelas = pagina.extract_tables()

            for tabela in tabelas:

                for linha in tabela:

                    registro = (
                        str(linha[0] or "").strip()
                        if linha else ""
                    )

                    if (
                        len(linha) == 6
                        and re.fullmatch(PADRAO_REGISTRO, registro)
                    ):
                        linhas.append(linha)

                    else:
                        linhas_descartadas.append({
                            "pagina": pagina.page_number,
                            "total_colunas": len(linha),
                            "conteudo": linha
                        })

    if not linhas:
        raise ValueError(
            "Nenhum registro de medicamento foi encontrado no PDF."
        )

    df = pd.DataFrame(linhas, columns=COLUNAS)

    df_descartadas = pd.DataFrame(
        linhas_descartadas,
        columns=["pagina", "total_colunas", "conteudo"]
    )

    return df, df_descartadas

# Tratamento dos Registros
def tratar_registros(df):
    """Realiza o tratamento dos dados extraídos do PDF."""

    df = df.copy()

    df = df.drop(columns=["HIST"])

    df = df.replace(r"\s+", " ", regex=True)

    for coluna in df.columns:
        df[coluna] = df[coluna].astype("string").str.strip()

    df["QTD"] = pd.to_numeric(
        df["QTD"],
        errors="coerce"
    )

    return df

# Validação dos Registros
def validar_registros(df):
    """Verifica inconsistências nos dados extraídos."""

    if df["QTD"].isna().any():
        raise ValueError(
            "Foram encontradas quantidades vazias ou inválidas no PDF."
        )

    if (df["QTD"] < 0).any():
        raise ValueError(
            "Foram encontradas quantidades negativas no PDF."
        )

    if (
        df["MEDICAMENTO"].isna() |
        df["MEDICAMENTO"].eq("")
    ).any():
        raise ValueError(
            "Foram encontrados registros sem nome do medicamento."
        )

# Função Principal para Extrair Inventário SNGPC
def extrair_inventario_sngpc(caminho_pdf):
    """Extrai, trata e valida o inventário SNGPC."""

    caminho_pdf = validar_arquivo_pdf(caminho_pdf)

    df, df_descartadas = extrair_registros(caminho_pdf)

    df = tratar_registros(df)

    validar_registros(df)

    return df, df_descartadas