# Importando Dados
from pathlib import Path

import pandas as pd


COLUNAS_OBRIGATORIAS = [
    "Código",
    "Produto",
    "Lote",
    "Validade",
    "Quantidade",
    "Unidade",
    "Registro MS",
    "Tipo de Produto"
]

PADRAO_REGISTRO = r"\d\.\d{3}\.\d{3}\.\d{3}\.\d{3}"

# Validação do Arquivo
def validar_arquivo_excel(caminho_excel):
    """Valida o arquivo Excel informado pelo usuário."""

    caminho_excel = Path(caminho_excel)

    if not caminho_excel.exists():
        raise FileNotFoundError(
            "O arquivo Excel informado não foi encontrado."
        )

    if not caminho_excel.is_file():
        raise ValueError(
            "O caminho informado não corresponde a um arquivo."
        )

    if caminho_excel.suffix.lower() != ".xlsx":
        raise ValueError(
            "Selecione um arquivo no formato XLSX."
        )

    return caminho_excel

# Leitura do Inventario
def ler_registros(caminho_excel):
    """Realiza a leitura do inventário do Sistema."""

    df = pd.read_excel(
        caminho_excel,
        sheet_name=0,
        header=0,
        dtype=str
    )

    df.columns = df.columns.str.strip()

    colunas_ausentes = [
        coluna
        for coluna in COLUNAS_OBRIGATORIAS
        if coluna not in df.columns
    ]

    if colunas_ausentes:
        raise ValueError(
            "Colunas obrigatórias não encontradas: "
            + ", ".join(colunas_ausentes)
        )

    if df.empty:
        raise ValueError(
            "O inventário do Sistema está vazio."
        )

    return df

# Tratando os Registros
def tratar_registros(df):
    """Realiza o tratamento inicial dos dados."""

    df = df.copy()

    df = df.replace(r"\s+", " ", regex=True)

    for coluna in df.columns:

        df[coluna] = (
            df[coluna]
            .astype("string")
            .str.strip()
        )

    df["Quantidade"] = pd.to_numeric(
        df["Quantidade"],
        errors="coerce"
    )

    return df

# Validação do Registro MS
def validar_registros(df):
    """Verifica inconsistências no inventário."""

    if df["Quantidade"].isna().any():
        raise ValueError(
            "Foram encontradas quantidades vazias ou inválidas."
        )

    if (df["Quantidade"] < 0).any():
        raise ValueError(
            "Foram encontradas quantidades negativas."
        )

    if (
        df["Produto"].isna() |
        df["Produto"].eq("")
    ).any():
        raise ValueError(
            "Foram encontrados registros sem descrição do produto."
        )

    registro_valido = (
        df["Registro MS"]
        .str.fullmatch(PADRAO_REGISTRO)
        .fillna(False)
    )

    if not registro_valido.all():

        total_invalidos = (~registro_valido).sum()

        raise ValueError(
            f"Foram encontrados {total_invalidos} "
            "registros MS inválidos."
        )

# Função Principal
def extrair_inventario_sistema(caminho_excel):
    """Lê, trata e valida o inventário do Sistema."""

    caminho_excel = validar_arquivo_excel(caminho_excel)

    df = ler_registros(caminho_excel)

    df = tratar_registros(df)

    validar_registros(df)

    return df