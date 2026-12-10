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

def identificar_cabecalho(caminho_excel):
    """Identifica automaticamente a linha do cabeçalho."""

    df_previa = pd.read_excel(
        caminho_excel,
        sheet_name=0,
        header=None,
        nrows=20,
        dtype=str
    )

    colunas_obrigatorias = set(
        COLUNAS_OBRIGATORIAS
    )

    for indice, linha in df_previa.iterrows():

        valores_linha = {
            str(valor).strip()
            for valor in linha.dropna()
        }

        if colunas_obrigatorias.issubset(
            valores_linha
        ):

            return int(indice)

    raise ValueError(
        "Não foi possível identificar o cabeçalho "
        "do inventário Sistema nas primeiras 20 linhas. "
        "Verifique se o arquivo possui todas as "
        "colunas obrigatórias."
    )

# Leitura do Inventario
def ler_registros(caminho_excel):
    """Realiza a leitura dos registros do inventário Sistema."""

    # Identifica a linha do cabeçalho
    linha_cabecalho = identificar_cabecalho(
        caminho_excel
    )

    # Realiza a leitura do inventário
    df = pd.read_excel(
        caminho_excel,
        sheet_name=0,
        header=linha_cabecalho,
        dtype=str
    )

    # Padroniza os nomes das colunas
    df.columns = df.columns.str.strip()

    # Verifica as colunas obrigatórias
    colunas_ausentes = [
        coluna
        for coluna in COLUNAS_OBRIGATORIAS
        if coluna not in df.columns
    ]

    if colunas_ausentes:

        raise ValueError(
            f"Colunas obrigatórias ausentes: "
            f"{', '.join(colunas_ausentes)}"
        )

    # Mantém somente as colunas do inventário
    df = df[COLUNAS_OBRIGATORIAS].copy()

    # Remove linhas completamente vazias
    df = df.dropna(how="all").reset_index(drop=True)

    # Verifica se existem registros
    if df.empty:

        raise ValueError(
            "O inventário Sistema não possui registros."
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