from src.pdf_reader import extrair_inventario_sngpc


def main():

    print("=" * 50)
    print("VALIDADOR DE INVENTÁRIOS SNGPC")
    print("=" * 50)

    caminho_pdf = input(
        "\nInforme o caminho do arquivo PDF: "
    ).strip().strip('"')

    try:

        df_sngpc, df_descartadas = extrair_inventario_sngpc(
            caminho_pdf
        )

        print("\nExtração realizada com sucesso!")

        print(f"Registros extraídos: {len(df_sngpc)}")
        print(f"Registros MS distintos: {df_sngpc['REGISTRO'].nunique()}")
        print(f"Quantidade total: {df_sngpc['QTD'].sum()}")
        print(f"Linhas descartadas: {len(df_descartadas)}")

        print("\nPrimeiros registros:")

        print(df_sngpc.head().to_string(index=False))

    except Exception as erro:

        print(f"\nErro durante a extração: {erro}")


if __name__ == "__main__":
    main()