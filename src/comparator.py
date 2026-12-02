# Importações
import pandas as pd

#Relacionamento dos inventários
def relacionar_inventarios(df_sistema, df_sngpc):
    """Relaciona os inventários pelo Registro MS."""

    df = pd.merge(
        df_sistema,
        df_sngpc,
        on="registro_ms",
        how="outer",
        indicator=True,
        validate="one_to_one"
    )

    df["presenca"] = df["_merge"].map({
        "left_only": "Somente Sistema",
        "right_only": "Somente SNGPC",
        "both": "Ambos"
    })

    df["presente_sistema"] = (
        df["_merge"] != "right_only"
    )

    df["presente_sngpc"] = (
        df["_merge"] != "left_only"
    )

    return df

# Tratamento de Dados
def tratar_quantidades(df):
    """Atribui zero às quantidades de produtos ausentes."""

    df = df.copy()

    df.loc[
        ~df["presente_sistema"],
        "quantidade_sistema"
    ] = 0

    df.loc[
        ~df["presente_sngpc"],
        "quantidade_sngpc"
    ] = 0

    colunas = [
        "quantidade_sistema",
        "quantidade_sngpc"
    ]

    if df[colunas].isna().any().any():
        raise ValueError(
            "Existem quantidades nulas na comparação."
        )

    if df[colunas].lt(0).any().any():
        raise ValueError(
            "Existem quantidades negativas na comparação."
        )

    if df[colunas].isin(
        [float("inf"), float("-inf")]
    ).any().any():
        raise ValueError(
            "Existem quantidades não finitas na comparação."
        )

    return df

# Calculo das diferenças
def calcular_diferencas(df):
    """Calcula as diferenças de estoque."""

    df = df.copy()

    df["diferenca"] = (
        df["quantidade_sistema"] -
        df["quantidade_sngpc"]
    )

    df["diferenca_absoluta"] = (
        df["diferenca"].abs()
    )

    df["possui_divergencia"] = (
        df["diferenca"] != 0
    )

    return df

# Classificação das divergências
def classificar_divergencia(linha):
    """Classifica individualmente um medicamento."""

    if linha["diferenca"] == 0:
        return "Sem divergência"

    if not linha["presente_sngpc"]:
        return "Somente no Sistema"

    if not linha["presente_sistema"]:
        return "Somente no SNGPC"

    if linha["diferenca"] > 0:
        return "Estoque maior no Sistema"

    return "Estoque maior no SNGPC"

# Aplicação da classificação
def classificar_inventario(df):
    """Aplica a classificação aos medicamentos."""

    df = df.copy()

    df["classificacao"] = df.apply(
        classificar_divergencia,
        axis=1
    )

    return df

# Validação do inventário
def validar_comparacao(df, df_sistema, df_sngpc):
    """Valida a integridade da comparação."""

    if not df["registro_ms"].is_unique:
        raise ValueError(
            "Existem registros MS duplicados na comparação."
        )

    registros_esperados = (
        set(df_sistema["registro_ms"]) |
        set(df_sngpc["registro_ms"])
    )

    if set(df["registro_ms"]) != registros_esperados:
        raise ValueError(
            "Registros MS não preservados na comparação."
        )

    # Validação individual das quantidades de cada fonte
    for fonte, inventario in [
        ("sistema", df_sistema),
        ("sngpc", df_sngpc)
    ]:

        coluna = f"quantidade_{fonte}"

        estoque_original = (
            inventario
            .set_index("registro_ms")[coluna]
            .sort_index()
        )

        estoque_comparado = (
            df.loc[df[f"presente_{fonte}"]]
            .set_index("registro_ms")[coluna]
            .sort_index()
        )

        try:
            pd.testing.assert_series_equal(
                estoque_original,
                estoque_comparado,
                check_dtype=False,
                check_exact=True
            )

        except AssertionError as erro:
            raise ValueError(
                f"Estoque {fonte} alterado na comparação."
            ) from erro

    # Validação das diferenças
    diferenca_esperada = (
        df["quantidade_sistema"] -
        df["quantidade_sngpc"]
    )

    if not df["diferenca"].eq(diferenca_esperada).all():
        raise ValueError(
            "Existem diferenças calculadas incorretamente."
        )

    if not df["diferenca_absoluta"].eq(
        diferenca_esperada.abs()
    ).all():
        raise ValueError(
            "Existem diferenças absolutas incorretas."
        )

    if not df["possui_divergencia"].eq(
        diferenca_esperada.ne(0)
    ).all():
        raise ValueError(
            "Identificação de divergências inconsistente."
        )

    # Validação das quantidades ausentes
    for fonte in ["sistema", "sngpc"]:

        ausentes = df.loc[
            ~df[f"presente_{fonte}"],
            f"quantidade_{fonte}"
        ]

        if not ausentes.eq(0).all():
            raise ValueError(
                f"Quantidades de produtos ausentes "
                f"incorretas em {fonte}."
            )

    # Validação das classificações
    sistema = df["quantidade_sistema"]
    sngpc = df["quantidade_sngpc"]

    ps = df["presente_sistema"]
    pa = df["presente_sngpc"]

    regras = {
        "Sem divergência": sistema.eq(sngpc),

        "Estoque maior no Sistema": (
            ps & pa & sistema.gt(sngpc)
        ),

        "Estoque maior no SNGPC": (
            ps & pa & sngpc.gt(sistema)
        ),

        "Somente no Sistema": (
            ps & ~pa & sistema.gt(0) & sngpc.eq(0)
        ),

        "Somente no SNGPC": (
            pa & ~ps & sngpc.gt(0) & sistema.eq(0)
        )
    }

    for classificacao, condicao in regras.items():

        classificados = (
            df["classificacao"] == classificacao
        )

        if not classificados.eq(condicao).all():
            raise ValueError(
                f"Classificação inconsistente: "
                f"{classificacao}."
            )

# Retorna Medicamentos com divergência
def obter_divergencias(df):
    """Retorna somente os medicamentos divergentes."""

    return (
        df.loc[df["possui_divergencia"]]
        .copy()
        .sort_values(
            by=["diferenca_absoluta", "registro_ms"],
            ascending=[False, True]
        )
        .reset_index(drop=True)
    )

# Retorna o Resumo
def gerar_resumo_comparacao(df):
    """Gera os indicadores gerais da comparação."""

    total = len(df)

    divergentes = int(
        df["possui_divergencia"].sum()
    )

    sem_divergencia = total - divergentes

    percentual_divergencia = (
        round(divergentes / total * 100, 2)
        if total > 0 else 0
    )

    percentual_concordancia = (
        round(sem_divergencia / total * 100, 2)
        if total > 0 else 0
    )

    resumo = {
        "total_medicamentos": total,

        "total_divergentes": divergentes,

        "total_sem_divergencia": sem_divergencia,

        "percentual_divergencia": percentual_divergencia,

        "percentual_concordancia": percentual_concordancia,

        "quantidade_sistema": (
            df["quantidade_sistema"].sum()
        ),

        "quantidade_sngpc": (
            df["quantidade_sngpc"].sum()
        ),

        "diferenca_liquida": (
            df["diferenca"].sum()
        ),

        "diferenca_absoluta": (
            df["diferenca_absoluta"].sum()
        ),

        "exclusivos_sem_divergencia": int(
            (
                (df["presenca"] != "Ambos") &
                (~df["possui_divergencia"])
            ).sum()
        )
    }

    return resumo

# Função Principal
def comparar_inventarios(df_sistema, df_sngpc):
    """Executa todo o processo de comparação."""

    df_comparacao = relacionar_inventarios(
        df_sistema,
        df_sngpc
    )

    df_comparacao = tratar_quantidades(
        df_comparacao
    )

    df_comparacao = calcular_diferencas(
        df_comparacao
    )

    df_comparacao = classificar_inventario(
        df_comparacao
    )

    validar_comparacao(
        df_comparacao,
        df_sistema,
        df_sngpc
    )

    df_comparacao = df_comparacao.drop(
        columns=["_merge"]
    )

    df_divergencias = obter_divergencias(
        df_comparacao
    )

    resumo = gerar_resumo_comparacao(
        df_comparacao
    )

    return df_comparacao, df_divergencias, resumo