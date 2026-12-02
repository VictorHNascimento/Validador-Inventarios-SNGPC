from src.pdf_reader import extrair_inventario_sngpc
from src.excel_reader import extrair_inventario_sistema
from src.data_processor import processar_inventarios
from src.comparator import comparar_inventarios


def main():

    print("=" * 50)
    print("VALIDADOR DE INVENTÁRIOS SNGPC")
    print("=" * 50)

    caminho_pdf = input(
        "\nInforme o caminho do inventário SNGPC (PDF): "
    ).strip().strip('"')

    caminho_excel = input(
        "Informe o caminho do inventário do Sistema (Excel): "
    ).strip().strip('"')

    try:

        # Importação dos inventários
        df_sngpc, df_descartadas = extrair_inventario_sngpc(
            caminho_pdf
        )

        df_sistema = extrair_inventario_sistema(
            caminho_excel
        )

        print("\nINVENTÁRIOS IMPORTADOS")
        print("-" * 50)

        print(f"Registros Sistema: {len(df_sistema)}")
        print(f"Registros SNGPC: {len(df_sngpc)}")
        print(f"Linhas descartadas do PDF: {len(df_descartadas)}")

        # Processamento dos inventários
        df_sistema_agrupado, df_sngpc_agrupado = (
            processar_inventarios(
                df_sistema,
                df_sngpc
            )
        )

        print("\nINVENTÁRIO DO SISTEMA")
        print("-" * 50)

        print(
            f"Registros MS distintos: "
            f"{len(df_sistema_agrupado)}"
        )

        print(
            f"Quantidade total: "
            f"{df_sistema_agrupado['quantidade_sistema'].sum()}"
        )

        print(
            f"Registros com múltiplos códigos: "
            f"{df_sistema_agrupado['multiplos_codigos'].sum()}"
        )

        print(
            f"Registros com múltiplas descrições: "
            f"{df_sistema_agrupado['multiplas_descricoes'].sum()}"
        )

        print("\nINVENTÁRIO SNGPC")
        print("-" * 50)

        print(
            f"Registros MS distintos: "
            f"{len(df_sngpc_agrupado)}"
        )

        print(
            f"Quantidade total: "
            f"{df_sngpc_agrupado['quantidade_sngpc'].sum()}"
        )

                # Comparação dos inventários
        df_comparacao, df_divergencias, resumo = (
            comparar_inventarios(
                df_sistema_agrupado,
                df_sngpc_agrupado
            )
        )

        print("\nRESULTADO DA COMPARAÇÃO")
        print("-" * 50)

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
            f"Percentual de divergência: "
            f"{resumo['percentual_divergencia']:.2f}%"
        )

        print(
            f"Percentual de concordância: "
            f"{resumo['percentual_concordancia']:.2f}%"
        )

        print(
            f"Diferença líquida: "
            f"{resumo['diferenca_liquida']}"
        )

        print(
            f"Diferença absoluta: "
            f"{resumo['diferenca_absoluta']}"
        )

        print(
            f"Medicamentos exclusivos sem divergência: "
            f"{resumo['exclusivos_sem_divergencia']}"
        )

        print("\nCLASSIFICAÇÃO DOS MEDICAMENTOS")
        print("-" * 50)

        classificacoes = (
            df_comparacao["classificacao"]
            .value_counts()
        )

        for classificacao, total in classificacoes.items():
            print(f"{classificacao}: {total}")

        print("\nComparação realizada com sucesso!")

    except Exception as erro:

        print(f"\nErro durante o processamento: {erro}")


if __name__ == "__main__":
    main()