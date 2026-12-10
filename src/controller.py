from pathlib import Path
from src.pdf_reader import extrair_inventario_sngpc
from src.excel_reader import extrair_inventario_sistema
from src.data_processor import processar_inventarios
from src.comparator import comparar_inventarios
from src.report_generator import gerar_relatorio

def notificar_progresso(
    callback,
    percentual,
    mensagem
):
    """Comunica o progresso do processamento."""

    if callback is not None:

        callback(
            percentual,
            mensagem
        )

def executar_comparacao(
    caminho_pdf,
    caminho_excel,
    caminho_relatorio,
    sobrescrever=False,
    callback_progresso=None
):
    """Executa o fluxo completo de comparação."""

    caminho_pdf = Path(caminho_pdf)

    caminho_excel = Path(caminho_excel)

    caminho_relatorio = Path(caminho_relatorio)

    # ==================================================
    # ETAPA 1 - IMPORTAÇÃO DOS INVENTÁRIOS
    # ==================================================

    notificar_progresso(
        callback_progresso,
        0.10,
        "Importando inventário SNGPC..."
    )

    df_sngpc, df_descartadas = (
        extrair_inventario_sngpc(
            caminho_pdf
        )
    )

    notificar_progresso(
        callback_progresso,
        0.25,
        "Importando inventário Sistema..."
    )

    df_sistema = extrair_inventario_sistema(
        caminho_excel
    )

    # ==================================================
    # ETAPA 2 - PROCESSAMENTO DOS INVENTÁRIOS
    # ==================================================

    notificar_progresso(
        callback_progresso,
        0.40,
        "Padronizando e agrupando inventários..."
    )

    (
        df_sistema_agrupado,
        df_sngpc_agrupado
    ) = processar_inventarios(
        df_sistema,
        df_sngpc
    )

    # ==================================================
    # ETAPA 3 - COMPARAÇÃO DOS INVENTÁRIOS
    # ==================================================

    notificar_progresso(
        callback_progresso,
        0.60,
        "Comparando inventários..."
    )

    (
        df_comparacao,
        df_divergencias,
        resumo
    ) = comparar_inventarios(
        df_sistema_agrupado,
        df_sngpc_agrupado
    )

    # ==================================================
    # ETAPA 4 - GERAÇÃO DO RELATÓRIO
    # ==================================================

    notificar_progresso(
        callback_progresso,
        0.80,
        "Gerando e validando relatório Excel..."
    )

    caminho_gerado = gerar_relatorio(
        df_comparacao=df_comparacao,
        df_divergencias=df_divergencias,
        resumo=resumo,
        caminho_relatorio=caminho_relatorio,
        sobrescrever=sobrescrever,
        arquivos_origem=(
            caminho_pdf,
            caminho_excel
        )
    )

    # ==================================================
    # RESULTADOS
    # ==================================================

    resultado = {
        "caminho_relatorio": caminho_gerado,
        "resumo": resumo,
        "registros_sistema": len(df_sistema),
        "registros_sngpc": len(df_sngpc),
        "linhas_descartadas_pdf": len(df_descartadas),
        "registros_ms_sistema": len(df_sistema_agrupado),
        "registros_ms_sngpc": len(df_sngpc_agrupado)
    }

    notificar_progresso(
        callback_progresso,
        1.0,
        "Processamento concluído com sucesso!"
    )

    return resultado