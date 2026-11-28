# Importando Bibliotecas
import pandas as pd


PADRAO_REGISTRO_MS = r"[0-9]{13}"

COLUNAS_SISTEMA = {
    "Código": "codigo",
    "Produto": "descricao",
    "Lote": "lote",
    "Validade": "validade",
    "Quantidade": "quantidade",
    "Unidade": "unidade",
    "Registro MS": "registro_ms_original",
    "Tipo de Produto": "tipo_produto"
}

COLUNAS_SNGPC = {
    "REGISTRO": "registro_ms_original",
    "MEDICAMENTO": "descricao",
    "APRESENTAÇÃO": "apresentacao",
    "FORMA FARM": "forma_farmaceutica",
    "QTD": "quantidade"
}

def normalizar_registro_ms(serie):
    """Remove a pontuação dos registros MS."""

    return (
        serie
        .astype("string")
        .str.strip()
        .str.replace(r"[.-]", "", regex=True)
    )

def consolidar_textos(serie):
    """Consolida valores textuais distintos."""

    valores = (
        serie
        .dropna()
        .astype("string")
        .str.strip()
    )

    valores = valores[valores.ne("")]

    return " | ".join(valores.unique())

def validar_registros_ms(df, fonte):
    """Valida os registros MS normalizados."""

    registros_validos = (
        df["registro_ms"]
        .str.fullmatch(PADRAO_REGISTRO_MS)
        .fillna(False)
    )

    total_invalidos = (~registros_validos).sum()

    if total_invalidos > 0:
        raise ValueError(
            f"Foram encontrados {total_invalidos} "
            f"registros MS inválidos no inventário {fonte}."
        )

def padronizar_inventario(df, colunas, fonte):
    """Padroniza a estrutura de um inventário."""

    df = df.copy()

    df = df.rename(columns=colunas)

    df["registro_ms"] = normalizar_registro_ms(
        df["registro_ms_original"]
    )

    validar_registros_ms(df, fonte)

    return df

def agrupar_sistema(df):
    """Agrupa o inventário do Sistema por Registro MS."""

    df_agrupado = (
        df.groupby("registro_ms", as_index=False)
        .agg(
            descricao_sistema=(
                "descricao", consolidar_textos
            ),
            quantidade_sistema=(
                "quantidade", "sum"
            ),
            codigos_sistema=(
                "codigo", consolidar_textos
            ),
            total_codigos=(
                "codigo", "nunique"
            ),
            total_descricoes=(
                "descricao", "nunique"
            ),
            total_registros_sistema=(
                "registro_ms", "size"
            ),
            unidade_sistema=(
                "unidade", consolidar_textos
            ),
            tipo_produto=(
                "tipo_produto", consolidar_textos
            )
        )
    )

    df_agrupado["multiplos_codigos"] = (
        df_agrupado["total_codigos"] > 1
    )

    df_agrupado["multiplas_descricoes"] = (
        df_agrupado["total_descricoes"] > 1
    )

    return df_agrupado

def agrupar_sngpc(df):
    """Agrupa o inventário SNGPC por Registro MS."""

    df_agrupado = (
        df.groupby("registro_ms", as_index=False)
        .agg(
            descricao_sngpc=(
                "descricao", consolidar_textos
            ),
            quantidade_sngpc=(
                "quantidade", "sum"
            ),
            apresentacao=(
                "apresentacao", consolidar_textos
            ),
            forma_farmaceutica=(
                "forma_farmaceutica", consolidar_textos
            ),
            total_registros_sngpc=(
                "registro_ms", "size"
            )
        )
    )

    return df_agrupado

def validar_agrupamento(df_antes, df_depois, fonte):
    """Valida a integridade dos dados agrupados."""

    if not df_depois["registro_ms"].is_unique:
        raise ValueError(
            f"Existem registros MS duplicados em {fonte}."
        )

    if df_antes["registro_ms"].nunique() != len(df_depois):
        raise ValueError(
            f"Quantidade de registros MS alterada em {fonte}."
        )

    if (
        len(df_antes) !=
        df_depois[f"total_registros_{fonte}"].sum()
    ):
        raise ValueError(
            f"Registros originais não preservados em {fonte}."
        )

    estoque_antes = (
        df_antes.groupby("registro_ms")["quantidade"]
        .sum()
        .sort_index()
    )

    estoque_depois = (
        df_depois
        .set_index("registro_ms")[f"quantidade_{fonte}"]
        .sort_index()
    )

    try:
        pd.testing.assert_series_equal(
            estoque_antes,
            estoque_depois,
            check_names=False,
            check_exact=True
        )

    except AssertionError as erro:
        raise ValueError(
            f"As quantidades foram alteradas durante "
            f"o agrupamento do inventário {fonte}."
        ) from erro

# Função Principal para Processamento dos Inventários
def processar_inventarios(df_sistema, df_sngpc):
    """Padroniza, agrupa e valida os dois inventários."""

    df_sistema_padronizado = padronizar_inventario(
        df_sistema,
        COLUNAS_SISTEMA,
        "Sistema"
    )

    df_sngpc_padronizado = padronizar_inventario(
        df_sngpc,
        COLUNAS_SNGPC,
        "SNGPC"
    )

    df_sistema_agrupado = agrupar_sistema(
        df_sistema_padronizado
    )

    df_sngpc_agrupado = agrupar_sngpc(
        df_sngpc_padronizado
    )

    validar_agrupamento(
        df_sistema_padronizado,
        df_sistema_agrupado,
        "sistema"
    )

    validar_agrupamento(
        df_sngpc_padronizado,
        df_sngpc_agrupado,
        "sngpc"
    )

    return df_sistema_agrupado, df_sngpc_agrupado