from pathlib import Path

from src.pdf_reader import extrair_inventario_sngpc

from src.excel_reader import extrair_inventario_sistema

from src.data_processor import processar_inventarios

from src.comparator import comparar_inventarios

from src.report_generator import (
    gerar_relatorio,
    NOME_RELATORIO
)


PASTA_PROJETO = Path(__file__).resolve().parent


def exibir_cabecalho():
    """Exibe o cabeçalho do programa."""

    print("=" * 65)
    print("VALIDADOR DE INVENTÁRIOS SNGPC".center(65))
    print("=" * 65)


def solicitar_arquivos():
    """Solicita os caminhos dos inventários."""

    caminho_pdf = input(
        "\nInforme o caminho do inventário SNGPC (PDF): "
    ).strip().strip('"')

    caminho_excel = input(
        "Informe o caminho do inventário Sistema (Excel): "
    ).strip().strip('"')

    if not caminho_pdf or not caminho_excel:

        raise ValueError(
            "Os dois arquivos devem ser informados."
        )

    return Path(caminho_pdf), Path(caminho_excel)


def exibir_resumo(resumo):
    """Exibe os resultados da comparação."""

    print("\n" + "=" * 65)
    print("RESUMO DA COMPARAÇÃO".center(65))
    print("=" * 65)

    print(
        f"Medicamentos comparados: "
        f"{resumo['total_medicamentos']}"
    )

    print(
        f"Medicamentos sem divergência: "
        f"{resumo['total_sem_divergencia']}"
    )

    print(
        f"Medicamentos com divergência: "
        f"{resumo['total_divergentes']}"
    )

    print(
        f"Percentual de concordância: "
        f"{resumo['percentual_concordancia']:.2f}%"
    )

    print(
        f"Percentual de divergência: "
        f"{resumo['percentual_divergencia']:.2f}%"
    )

    print("-" * 65)

    print(
        f"Quantidade total Sistema: "
        f"{resumo['quantidade_sistema']}"
    )

    print(
        f"Quantidade total SNGPC: "
        f"{resumo['quantidade_sngpc']}"
    )

    print(
        f"Diferença líquida: "
        f"{resumo['diferenca_liquida']}"
    )

    print(
        f"Diferença absoluta total: "
        f"{resumo['diferenca_absoluta']}"
    )

    print(
        f"Exclusivos sem divergência: "
        f"{resumo['exclusivos_sem_divergencia']}"
    )

def solicitar_destino_relatorio():
    """Solicita o diretório e o nome do relatório."""

    pasta_padrao = (
        PASTA_PROJETO
        / "data"
        / "output"
    )

    print("\nCONFIGURAÇÃO DO RELATÓRIO")
    print("-" * 65)

    print(f"\nPasta padrão: {pasta_padrao}")

    pasta_informada = input(
        "Informe a pasta de destino "
        "(Enter para utilizar a padrão): "
    ).strip().strip('"')

    if pasta_informada:

        pasta_destino = Path(
            pasta_informada
        ).expanduser()

    else:

        pasta_destino = pasta_padrao

    print(f"\nNome padrão: {NOME_RELATORIO}")

    nome_informado = input(
        "Informe o nome do relatório "
        "(Enter para utilizar o padrão): "
    ).strip().strip('"')

    if nome_informado:

        nome_relatorio = nome_informado

    else:

        nome_relatorio = NOME_RELATORIO

    # Valida os caracteres do nome do arquivo
    caracteres_invalidos = '<>:"/\\|?*'

    if (
        any(
            caractere in nome_relatorio
            for caractere in caracteres_invalidos
        )
        or nome_relatorio in (".", "..")
    ):

        raise ValueError(
            "O nome do relatório contém "
            "caracteres inválidos."
        )

    # Adiciona a extensão automaticamente
    if not nome_relatorio.lower().endswith(".xlsx"):

        nome_relatorio += ".xlsx"

    caminho_relatorio = (
        pasta_destino
        / nome_relatorio
    ).resolve()

    return caminho_relatorio

def main():
    """Executa o fluxo completo do programa."""

    exibir_cabecalho()

    try:

        # Solicitação dos arquivos
        caminho_pdf, caminho_excel = solicitar_arquivos()

        # ==========================================
        # IMPORTAÇÃO
        # ==========================================

        print("\n[1/4] Importando inventários...")

        df_sngpc, df_descartadas = (
            extrair_inventario_sngpc(caminho_pdf)
        )

        df_sistema = extrair_inventario_sistema(
            caminho_excel
        )

        print(f"Registros Sistema: {len(df_sistema)}")

        print(f"Registros SNGPC: {len(df_sngpc)}")

        print(
            f"Linhas descartadas do PDF: "
            f"{len(df_descartadas)}"
        )

        # ==========================================
        # PROCESSAMENTO
        # ==========================================

        print("\n[2/4] Processando inventários...")

        df_sistema_agrupado, df_sngpc_agrupado = (
            processar_inventarios(
                df_sistema,
                df_sngpc
            )
        )

        print(
            f"Registros MS distintos - Sistema: "
            f"{len(df_sistema_agrupado)}"
        )

        print(
            f"Registros MS distintos - SNGPC: "
            f"{len(df_sngpc_agrupado)}"
        )

        # ==========================================
        # COMPARAÇÃO
        # ==========================================

        print("\n[3/4] Comparando inventários...")

        df_comparacao, df_divergencias, resumo = (
            comparar_inventarios(
                df_sistema_agrupado,
                df_sngpc_agrupado
            )
        )

        exibir_resumo(resumo)

        # ==========================================
        # GERAÇÃO DO RELATÓRIO
        # ==========================================

        print("\n[4/4] Gerando relatório Excel...")

        caminho_relatorio = solicitar_destino_relatorio()

        print(f"\nDestino do relatório: {caminho_relatorio}")

        sobrescrever = False

        if caminho_relatorio.exists():

            resposta = input(
                "\nJá existe um relatório neste destino. "
                "Deseja substituí-lo? (S/N): "
            ).strip().lower()

            if resposta != "s":

                print(
                    "\nGeração cancelada. "
                    "O relatório anterior foi preservado."
                )

                return

            sobrescrever = True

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

        print("\n" + "=" * 65)
        print("PROCESSAMENTO CONCLUÍDO COM SUCESSO".center(65))
        print("=" * 65)

        print("\nRelatório gerado e validado com sucesso!")

        print(f"\nArquivo: {caminho_gerado.name}")

        print(f"Local: {caminho_gerado}")

        print(
            f"Tamanho: "
            f"{caminho_gerado.stat().st_size / 1024:.2f} KB"
        )

    except Exception as erro:

        print("\n" + "=" * 65)
        print("ERRO DURANTE O PROCESSAMENTO".center(65))
        print("=" * 65)

        print(f"\nTipo: {type(erro).__name__}")

        print(f"Descrição: {erro}")


if __name__ == "__main__":

    main()