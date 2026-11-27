from src.pdf_reader import extrair_inventario_sngpc
from src.excel_reader import extrair_inventario_sistema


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

        df_sngpc, df_descartadas = extrair_inventario_sngpc(
            caminho_pdf
        )

        df_sistema = extrair_inventario_sistema(
            caminho_excel
        )

        print("\nINVENTÁRIO SNGPC")
        print("-" * 50)

        print(f"Registros: {len(df_sngpc)}")
        print(f"Registros MS distintos: {df_sngpc['REGISTRO'].nunique()}")
        print(f"Quantidade total: {df_sngpc['QTD'].sum()}")
        print(f"Linhas descartadas: {len(df_descartadas)}")

        print("\nINVENTÁRIO DO SISTEMA")
        print("-" * 50)

        print(f"Registros: {len(df_sistema)}")
        print(f"Registros MS distintos: {df_sistema['Registro MS'].nunique()}")
        print(f"Quantidade total: {df_sistema['Quantidade'].sum()}")

        print("\nInventários importados com sucesso!")

    except Exception as erro:

        print(f"\nErro durante a importação: {erro}")


if __name__ == "__main__":
    main()