# ==================================================
#  Importando Bibliotecas
# ==================================================
from pathlib import Path

import pandas as pd
import math
import os

from tempfile import TemporaryDirectory
from openpyxl import load_workbook
from openpyxl.styles import (
    Font,
    PatternFill,
    Alignment
)
from openpyxl.utils import get_column_letter
from openpyxl.formatting.rule import CellIsRule
from openpyxl.chart import BarChart, Reference
from openpyxl.drawing.spreadsheet_drawing import (
    OneCellAnchor,
    AnchorMarker
)

from openpyxl.drawing.xdr import XDRPositiveSize2D
from openpyxl.utils.units import (
    pixels_to_EMU,
    cm_to_EMU
)

# ==================================================
# CONFIGURAÇÕES DO RELATÓRIO
# ==================================================
NOME_RELATORIO = "Relatorio_Divergencias_SNGPC.xlsx"

ABA_RESUMO = "Resumo"
ABA_DIVERGENCIAS = "Divergências"
ABA_COMPARACAO = "Comparação completa"

ABAS_RELATORIO = [
    ABA_RESUMO,
    ABA_DIVERGENCIAS,
    ABA_COMPARACAO
]

CLASSIFICACOES = [
    "Sem divergência",
    "Estoque maior no Sistema",
    "Estoque maior no SNGPC",
    "Somente no SNGPC",
    "Somente no Sistema"
]

# ==================================================
# COLUNAS DO RELATÓRIO
# ==================================================

COLUNAS_RELATORIO = {
    "registro_ms": "Registro MS",
    "codigos_sistema": "Código(s) Sistema",
    "descricao_sistema": "Produto Sistema",
    "descricao_sngpc": "Produto SNGPC",
    "quantidade_sistema": "Qtd. Sistema",
    "quantidade_sngpc": "Qtd. SNGPC",
    "diferenca": "Diferença",
    "diferenca_absoluta": "Diferença absoluta",
    "classificacao": "Classificação",
    "presenca": "Presença",
    "apresentacao": "Apresentação SNGPC",
    "forma_farmaceutica": "Forma farmacêutica",
    "unidade_sistema": "Unidade Sistema",
    "tipo_produto": "Tipo de produto",
    "multiplos_codigos": "Múltiplos códigos",
    "multiplas_descricoes": "Múltiplas descrições"
}

COLUNAS_TEXTUAIS = [
    "codigos_sistema",
    "descricao_sistema",
    "descricao_sngpc",
    "apresentacao",
    "forma_farmaceutica",
    "unidade_sistema",
    "tipo_produto"
]

COLUNAS_ALERTAS = [
    "multiplos_codigos",
    "multiplas_descricoes"
]

# ==================================================
# IDENTIDADE VISUAL
# ==================================================

COR_PRINCIPAL = "217346"
COR_BRANCO = "FFFFFF"

COR_AZUL = "1D4ED8"
COR_VERMELHO = "B91C1C"
COR_VERDE = "166534"

COR_FUNDO_AZUL = "DBEAFE"
COR_FUNDO_VERMELHO = "FEE2E2"
COR_FUNDO_VERDE = "DCFCE7"
COR_FUNDO_AMARELO = "FEF3C7"
COR_FUNDO_ALTERNADO = "F3F4F6"

COR_TEXTO_ALERTA = "92400E"
COR_SUBTITULO = "64748B"

# ==================================================
# ESTILOS DO EXCEL
# ==================================================

FONTE_CABECALHO = Font(
    name="Calibri",
    size=11,
    bold=True,
    color=COR_BRANCO
)

PREENCHIMENTO_CABECALHO = PatternFill(
    fill_type="solid",
    fgColor=COR_PRINCIPAL
)

ALINHAMENTO_CABECALHO = Alignment(
    horizontal="center",
    vertical="center",
    wrap_text=True
)

FORMATO_INTEIRO = "#,##0"
FORMATO_DECIMAL = "#,##0.########"
FORMATO_PERCENTUAL = "0.00%"
FORMATO_TEXTO = "@"

# ==================================================
# CONFIGURAÇÕES DO GRÁFICO
# ==================================================

GRAFICO_LARGURA = 17
GRAFICO_ALTURA = 10.5

GRAFICO_COLUNA = 2
GRAFICO_LINHA = 2

GRAFICO_ESPACAMENTO_HORIZONTAL = 25
GRAFICO_ESPACAMENTO_VERTICAL = 0

# ==================================================
# PREPARAÇÃO DOS DADOS DO RELATÓRIO
# ==================================================

def preparar_indicadores_gerais(resumo):
    """Prepara os indicadores gerais da comparação."""

    return pd.DataFrame({
        "Indicador": [
            "Total de medicamentos comparados",
            "Medicamentos sem divergência",
            "Medicamentos com divergência",
            "Percentual de concordância",
            "Percentual de divergência",
            "Quantidade total Sistema",
            "Quantidade total SNGPC",
            "Diferença líquida",
            "Diferença absoluta total",
            "Medicamentos exclusivos sem divergência"
        ],

        "Resultado": [
            resumo["total_medicamentos"],
            resumo["total_sem_divergencia"],
            resumo["total_divergentes"],
            resumo["percentual_concordancia"] / 100,
            resumo["percentual_divergencia"] / 100,
            resumo["quantidade_sistema"],
            resumo["quantidade_sngpc"],
            resumo["diferenca_liquida"],
            resumo["diferenca_absoluta"],
            resumo["exclusivos_sem_divergencia"]
        ]
    })

def preparar_classificacoes(df_comparacao):
    """Prepara a distribuição das classificações."""

    df_classificacoes = (
        df_comparacao
        .groupby("classificacao")
        .agg(
            total_medicamentos=("registro_ms", "size"),
            quantidade_sistema=("quantidade_sistema", "sum"),
            quantidade_sngpc=("quantidade_sngpc", "sum"),
            diferenca_liquida=("diferenca", "sum"),
            diferenca_absoluta=("diferenca_absoluta", "sum")
        )
    )

    # Garante a presença das cinco classificações
    df_classificacoes = (
        df_classificacoes
        .reindex(CLASSIFICACOES, fill_value=0)
        .reset_index()
    )

    total_medicamentos = len(df_comparacao)

    if total_medicamentos > 0:

        df_classificacoes["percentual"] = (
            df_classificacoes["total_medicamentos"]
            / total_medicamentos
        )

    else:

        df_classificacoes["percentual"] = 0.0

    df_classificacoes = df_classificacoes.rename(
        columns={
            "classificacao": "Classificação",
            "total_medicamentos": "Medicamentos",
            "quantidade_sistema": "Qtd. Sistema",
            "quantidade_sngpc": "Qtd. SNGPC",
            "diferenca_liquida": "Diferença líquida",
            "diferenca_absoluta": "Diferença absoluta",
            "percentual": "Percentual"
        }
    )

    return df_classificacoes

def preparar_alertas(df_comparacao):
    """Prepara os indicadores de alertas cadastrais."""

    multiplos_codigos = (
        df_comparacao["multiplos_codigos"].eq(True)
    )

    multiplas_descricoes = (
        df_comparacao["multiplas_descricoes"].eq(True)
    )

    return pd.DataFrame({
        "Indicador": [
            "Registros MS com múltiplos códigos internos",
            "Registros MS com múltiplas descrições",
            "Registros MS com pelo menos um alerta cadastral"
        ],

        "Resultado": [
            multiplos_codigos.sum(),
            multiplas_descricoes.sum(),
            (
                multiplos_codigos |
                multiplas_descricoes
            ).sum()
        ]
    })

def preparar_aba_detalhada(df):
    """Prepara os registros para as abas detalhadas."""

    colunas_ausentes = [
        coluna
        for coluna in COLUNAS_RELATORIO
        if coluna not in df.columns
    ]

    if colunas_ausentes:

        raise ValueError(
            f"Colunas ausentes no relatório: "
            f"{colunas_ausentes}"
        )

    df_relatorio = df[
        list(COLUNAS_RELATORIO.keys())
    ].copy()

    # Preserva o Registro MS como texto
    df_relatorio["registro_ms"] = (
        df_relatorio["registro_ms"]
        .astype("string")
    )

    # Trata as informações textuais
    for coluna in COLUNAS_TEXTUAIS:

        df_relatorio[coluna] = (
            df_relatorio[coluna]
            .astype("string")
            .fillna("")
        )

    # Trata os alertas cadastrais
    for coluna in COLUNAS_ALERTAS:

        df_relatorio[coluna] = (
            df_relatorio[coluna]
            .map({
                True: "Sim",
                False: "Não"
            })
            .fillna("Não se aplica")
        )

    # Renomeia as colunas
    df_relatorio = df_relatorio.rename(
        columns=COLUNAS_RELATORIO
    )

    return df_relatorio.reset_index(drop=True)

def preparar_aba_completa(df_comparacao):
    """Prepara todos os medicamentos comparados."""

    df_relatorio = preparar_aba_detalhada(
        df_comparacao
    )

    return (
        df_relatorio
        .sort_values(by="Registro MS")
        .reset_index(drop=True)
    )

def preparar_aba_divergencias(df_divergencias):
    """Prepara e ordena os medicamentos divergentes."""

    df_relatorio = preparar_aba_detalhada(
        df_divergencias
    )

    return (
        df_relatorio
        .sort_values(
            by=["Diferença absoluta", "Registro MS"],
            ascending=[False, True]
        )
        .reset_index(drop=True)
    )

def preparar_dados_relatorio(
    df_comparacao,
    df_divergencias,
    resumo
):
    """Centraliza a preparação dos dados do relatório."""

    return {
        "indicadores": preparar_indicadores_gerais(
            resumo
        ),

        "classificacoes": preparar_classificacoes(
            df_comparacao
        ),

        "alertas": preparar_alertas(
            df_comparacao
        ),

        "divergencias": preparar_aba_divergencias(
            df_divergencias
        ),

        "comparacao_completa": preparar_aba_completa(
            df_comparacao
        )
    }

# ==================================================
# POSICIONAMENTO DAS TABELAS
# ==================================================

LINHA_INDICADORES = 4
LINHA_CLASSIFICACOES = 18
LINHA_ALERTAS = 27

# ==================================================
# EXPORTAÇÃO DO RELATÓRIO
# ==================================================

def validar_caminho_relatorio(
    caminho_relatorio,
    sobrescrever=False
):
    """Valida o caminho de destino do relatório."""

    caminho = Path(caminho_relatorio)

    if caminho.suffix.lower() != ".xlsx":

        raise ValueError(
            "O relatório deve possuir a extensão .xlsx."
        )

    if caminho.exists():

        if not caminho.is_file():

            raise ValueError(
                "O caminho informado não corresponde "
                "a um arquivo válido."
            )

        if not sobrescrever:

            raise FileExistsError(
                f"Já existe um relatório neste caminho: "
                f"{caminho}"
            )

    # Cria a pasta de destino, caso não exista
    caminho.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    return caminho

def exportar_relatorio_excel(
    dados_relatorio,
    caminho_relatorio,
    sobrescrever=False
):
    """Exporta os dados do relatório para Excel."""

    caminho = validar_caminho_relatorio(
        caminho_relatorio,
        sobrescrever=sobrescrever
    )

    try:

        with pd.ExcelWriter(
            caminho,
            engine="openpyxl"
        ) as writer:

            # Aba Resumo - Indicadores gerais
            dados_relatorio["indicadores"].to_excel(
                writer,
                sheet_name=ABA_RESUMO,
                startrow=LINHA_INDICADORES - 1,
                index=False
            )

            # Aba Resumo - Classificações
            dados_relatorio["classificacoes"].to_excel(
                writer,
                sheet_name=ABA_RESUMO,
                startrow=LINHA_CLASSIFICACOES - 1,
                index=False
            )

            # Aba Resumo - Alertas cadastrais
            dados_relatorio["alertas"].to_excel(
                writer,
                sheet_name=ABA_RESUMO,
                startrow=LINHA_ALERTAS - 1,
                index=False
            )

            # Aba Divergências
            dados_relatorio["divergencias"].to_excel(
                writer,
                sheet_name=ABA_DIVERGENCIAS,
                index=False
            )

            # Aba Comparação completa
            dados_relatorio["comparacao_completa"].to_excel(
                writer,
                sheet_name=ABA_COMPARACAO,
                index=False
            )

            # Preserva os valores textuais como texto,
            # evitando que sejam interpretados como fórmulas
            for ws in writer.book.worksheets:

                for linha in ws.iter_rows():

                    for celula in linha:

                        if isinstance(celula.value, str):

                            celula.data_type = "s"

    except PermissionError as erro:

        raise PermissionError(
            "Não foi possível salvar o relatório. "
            "Verifique se o arquivo está aberto no Excel "
            "ou se você possui permissão de gravação."
        ) from erro

    return caminho

# ==================================================
# FORMATAÇÃO DO RELATÓRIO
# ==================================================

def formatar_cabecalho(ws, linha, total_colunas):
    """Aplica o estilo padrão aos cabeçalhos."""

    for coluna in range(1, total_colunas + 1):

        celula = ws.cell(
            row=linha,
            column=coluna
        )

        celula.font = FONTE_CABECALHO
        celula.fill = PREENCHIMENTO_CABECALHO
        celula.alignment = ALINHAMENTO_CABECALHO

    ws.row_dimensions[linha].height = 30


def ajustar_largura_colunas(
    ws,
    largura_minima=12,
    largura_maxima=55
):
    """Ajusta a largura conforme o conteúdo."""

    for coluna in ws.columns:

        maior_tamanho = max(
            (
                len(str(celula.value))
                for celula in coluna
                if celula.value is not None
            ),
            default=0
        )

        largura = min(
            max(maior_tamanho + 3, largura_minima),
            largura_maxima
        )

        letra_coluna = get_column_letter(
            coluna[0].column
        )

        ws.column_dimensions[letra_coluna].width = largura


def formatar_numero(celula):
    """Define o formato adequado para valores numéricos."""

    if isinstance(celula.value, (int, float)):

        if float(celula.value).is_integer():

            celula.number_format = FORMATO_INTEIRO

        else:

            celula.number_format = FORMATO_DECIMAL

def formatar_aba_detalhada(ws):
    """Formata as abas detalhadas do relatório."""

    total_linhas = ws.max_row
    total_colunas = ws.max_column

    formatar_cabecalho(
        ws,
        linha=1,
        total_colunas=total_colunas
    )

    ajustar_largura_colunas(ws)

    # Configurações de visualização
    ws.freeze_panes = "B2"
    ws.auto_filter.ref = ws.dimensions
    ws.sheet_view.showGridLines = False
    ws.sheet_properties.tabColor = COR_PRINCIPAL

    # Formatação das linhas
    for linha in ws.iter_rows(min_row=2):

        for celula in linha:

            celula.alignment = Alignment(
                vertical="center",
                wrap_text=True
            )

            if celula.row % 2 == 0:

                celula.fill = PatternFill(
                    fill_type="solid",
                    fgColor=COR_FUNDO_ALTERNADO
                )

            # Registro MS e códigos internos
            if celula.column in (1, 2):

                celula.number_format = FORMATO_TEXTO

                if celula.value is not None:

                    celula.value = str(celula.value)
                    celula.data_type = "s"

            # Colunas de quantidades e diferenças
            elif celula.column in (5, 6, 7, 8):

                formatar_numero(celula)

                celula.alignment = Alignment(
                    horizontal="center",
                    vertical="center"
                )

    # Larguras específicas
    larguras = {
        "A": 19,
        "B": 22,
        "C": 50,
        "D": 40,
        "E": 15,
        "F": 15,
        "G": 15,
        "H": 18,
        "I": 30,
        "J": 20,
        "K": 50,
        "L": 35,
        "M": 18,
        "N": 30,
        "O": 18,
        "P": 18
    }

    for coluna, largura in larguras.items():

        ws.column_dimensions[coluna].width = largura

    for linha in range(2, total_linhas + 1):

        ws.row_dimensions[linha].height = 45

def formatar_diferencas(ws):
    """Destaca visualmente as diferenças de estoque."""

    if ws.max_row < 2:
        return

    intervalo = f"G2:G{ws.max_row}"

    regras = [
        (
            "greaterThan",
            COR_AZUL,
            COR_FUNDO_AZUL
        ),
        (
            "lessThan",
            COR_VERMELHO,
            COR_FUNDO_VERMELHO
        ),
        (
            "equal",
            COR_VERDE,
            COR_FUNDO_VERDE
        )
    ]

    for operador, cor_fonte, cor_fundo in regras:

        regra = CellIsRule(
            operator=operador,
            formula=["0"],
            font=Font(
                bold=True,
                color=cor_fonte
            ),
            fill=PatternFill(
                fill_type="solid",
                fgColor=cor_fundo
            )
        )

        ws.conditional_formatting.add(
            intervalo,
            regra
        )

def formatar_alertas(ws):
    """Destaca os alertas cadastrais."""

    for linha in range(2, ws.max_row + 1):

        for coluna in (15, 16):

            celula = ws.cell(
                row=linha,
                column=coluna
            )

            celula.alignment = Alignment(
                horizontal="center",
                vertical="center",
                wrap_text=True
            )

            if celula.value == "Sim":

                celula.fill = PatternFill(
                    fill_type="solid",
                    fgColor=COR_FUNDO_AMARELO
                )

                celula.font = Font(
                    bold=True,
                    color=COR_TEXTO_ALERTA
                )

def formatar_secao(
    ws,
    linha,
    titulo,
    total_colunas
):
    """Cria uma faixa de título para uma seção."""

    ws.merge_cells(
        start_row=linha,
        start_column=1,
        end_row=linha,
        end_column=total_colunas
    )

    celula = ws.cell(
        row=linha,
        column=1
    )

    celula.value = titulo

    celula.font = Font(
        name="Calibri",
        size=12,
        bold=True,
        color=COR_BRANCO
    )

    celula.fill = PREENCHIMENTO_CABECALHO

    celula.alignment = Alignment(
        horizontal="left",
        vertical="center",
        indent=1
    )

    ws.row_dimensions[linha].height = 26

def formatar_aba_resumo(ws):
    """Aplica a identidade visual da aba Resumo."""

    ws.sheet_view.showGridLines = False
    ws.sheet_properties.tabColor = COR_PRINCIPAL

    # Título principal
    ws.merge_cells("A1:G1")

    ws["A1"] = "VALIDADOR DE INVENTÁRIOS SNGPC"

    ws["A1"].font = Font(
        name="Calibri",
        size=18,
        bold=True,
        color=COR_BRANCO
    )

    ws["A1"].fill = PREENCHIMENTO_CABECALHO

    ws["A1"].alignment = Alignment(
        horizontal="center",
        vertical="center"
    )

    ws.row_dimensions[1].height = 40

    # Subtítulo
    ws.merge_cells("A2:G2")

    ws["A2"] = "Resumo da comparação dos inventários"

    ws["A2"].font = Font(
        name="Calibri",
        size=12,
        italic=True,
        color=COR_SUBTITULO
    )

    ws["A2"].alignment = Alignment(
        horizontal="center",
        vertical="center"
    )

    ws.row_dimensions[2].height = 25

    # Títulos das seções
    formatar_secao(
        ws,
        LINHA_INDICADORES - 1,
        "INDICADORES GERAIS",
        2
    )

    formatar_secao(
        ws,
        LINHA_CLASSIFICACOES - 1,
        "DISTRIBUIÇÃO DAS CLASSIFICAÇÕES",
        7
    )

    formatar_secao(
        ws,
        LINHA_ALERTAS - 1,
        "ALERTAS CADASTRAIS",
        2
    )

    # Cabeçalhos
    formatar_cabecalho(ws, LINHA_INDICADORES, 2)
    formatar_cabecalho(ws, LINHA_CLASSIFICACOES, 7)
    formatar_cabecalho(ws, LINHA_ALERTAS, 2)

    # Larguras das colunas
    larguras = {
        "A": 58,
        "B": 18,
        "C": 18,
        "D": 18,
        "E": 22,
        "F": 22,
        "G": 18
    }

    for coluna, largura in larguras.items():

        ws.column_dimensions[coluna].width = largura

    # Intervalos das tabelas
    intervalos = [
        (
            LINHA_INDICADORES + 1,
            LINHA_INDICADORES + 10,
            2
        ),
        (
            LINHA_CLASSIFICACOES + 1,
            LINHA_CLASSIFICACOES + len(CLASSIFICACOES),
            7
        ),
        (
            LINHA_ALERTAS + 1,
            LINHA_ALERTAS + 3,
            2
        )
    ]

    for inicio, fim, total_colunas in intervalos:

        for linha in range(inicio, fim + 1):

            ws.row_dimensions[linha].height = 23

            for coluna in range(1, total_colunas + 1):

                celula = ws.cell(
                    row=linha,
                    column=coluna
                )

                celula.alignment = Alignment(
                    horizontal=(
                        "left" if coluna == 1
                        else "center"
                    ),
                    vertical="center",
                    wrap_text=True
                )

                if linha % 2 == 0:

                    celula.fill = PatternFill(
                        fill_type="solid",
                        fgColor=COR_FUNDO_ALTERNADO
                    )

                if coluna > 1:

                    formatar_numero(celula)

    # Formatação dos percentuais
    ws["B8"].number_format = FORMATO_PERCENTUAL
    ws["B9"].number_format = FORMATO_PERCENTUAL

    for linha in range(
        LINHA_CLASSIFICACOES + 1,
        LINHA_CLASSIFICACOES + len(CLASSIFICACOES) + 1
    ):

        ws.cell(
            row=linha,
            column=7
        ).number_format = FORMATO_PERCENTUAL

    ws.freeze_panes = "A3"

def destacar_indicadores(ws):
    """Destaca os principais resultados da comparação."""

    # Indicadores de concordância
    for endereco in ("B6", "B8"):

        ws[endereco].font = Font(
            bold=True,
            size=12,
            color=COR_VERDE
        )

    # Indicadores de divergência
    for endereco in ("B7", "B9"):

        ws[endereco].font = Font(
            bold=True,
            size=12,
            color=COR_VERMELHO
        )

    # Diferença líquida
    diferenca = ws["B12"].value

    if diferenca > 0:

        cor = COR_AZUL

    elif diferenca < 0:

        cor = COR_VERMELHO

    else:

        cor = COR_VERDE

    ws["B12"].font = Font(
        bold=True,
        size=12,
        color=cor
    )

    # Alertas cadastrais
    for linha in range(
        LINHA_ALERTAS + 1,
        LINHA_ALERTAS + 4
    ):

        celula = ws.cell(
            row=linha,
            column=2
        )

        if celula.value > 0:

            celula.fill = PatternFill(
                fill_type="solid",
                fgColor=COR_FUNDO_AMARELO
            )

            celula.font = Font(
                bold=True,
                color=COR_TEXTO_ALERTA
            )

def criar_grafico_divergencias(
    ws,
    df_classificacoes
):
    """Cria o gráfico de distribuição das divergências."""

    df_grafico = (
        df_classificacoes.loc[
            (
                df_classificacoes["Classificação"]
                != "Sem divergência"
            )
            & (
                df_classificacoes["Medicamentos"] > 0
            ),
            ["Classificação", "Medicamentos"]
        ]
        .sort_values(
            "Medicamentos",
            ascending=False
        )
        .reset_index(drop=True)
    )

    # Não cria gráfico quando não existem divergências
    if df_grafico.empty:
        return

    # Dados auxiliares do gráfico
    ws["J1"] = "Classificação"
    ws["K1"] = "Medicamentos"

    for linha, registro in enumerate(
        df_grafico.itertuples(
            index=False,
            name=None
        ),
        start=2
    ):

        ws.cell(
            row=linha,
            column=10,
            value=registro[0]
        )

        ws.cell(
            row=linha,
            column=11,
            value=int(registro[1])
        )

    ultima_linha = len(df_grafico) + 1

    dados = Reference(
        ws,
        min_col=11,
        min_row=1,
        max_row=ultima_linha
    )

    categorias = Reference(
        ws,
        min_col=10,
        min_row=2,
        max_row=ultima_linha
    )

    grafico = BarChart()

    grafico.type = "bar"
    grafico.style = 10

    grafico.title = "Distribuição das divergências"

    grafico.x_axis.title = None
    grafico.y_axis.title = "Medicamentos"

    grafico.add_data(
        dados,
        titles_from_data=True
    )

    grafico.set_categories(categorias)

    grafico.legend = None

    # Dimensões
    grafico.width = GRAFICO_LARGURA
    grafico.height = GRAFICO_ALTURA

    # Ordenação das categorias
    grafico.x_axis.scaling.orientation = "maxMin"

    grafico.series[0].graphicalProperties.solidFill = (
        COR_PRINCIPAL
    )

    # Permite utilizar dados de colunas ocultas
    grafico.visible_cells_only = False

    # Posicionamento e dimensões do gráfico
    grafico.anchor = OneCellAnchor(

        _from=AnchorMarker(
            col=GRAFICO_COLUNA,
            row=GRAFICO_LINHA,

            colOff=pixels_to_EMU(
                GRAFICO_ESPACAMENTO_HORIZONTAL
            ),

            rowOff=pixels_to_EMU(
                GRAFICO_ESPACAMENTO_VERTICAL
            )
        ),

        ext=XDRPositiveSize2D(
            cx=cm_to_EMU(GRAFICO_LARGURA),
            cy=cm_to_EMU(GRAFICO_ALTURA)
        )
    )

    ws.add_chart(grafico)

    # Oculta os dados auxiliares
    ws.column_dimensions["J"].hidden = True
    ws.column_dimensions["K"].hidden = True

def formatar_relatorio_excel(
    caminho_relatorio,
    dados_relatorio
):
    """Aplica toda a formatação ao relatório Excel."""

    wb = load_workbook(caminho_relatorio)

    try:

        # Abas detalhadas
        for nome_aba in (
            ABA_DIVERGENCIAS,
            ABA_COMPARACAO
        ):

            ws = wb[nome_aba]

            formatar_aba_detalhada(ws)
            formatar_diferencas(ws)
            formatar_alertas(ws)

        # Aba Resumo
        ws_resumo = wb[ABA_RESUMO]

        formatar_aba_resumo(ws_resumo)

        destacar_indicadores(ws_resumo)

        criar_grafico_divergencias(
            ws_resumo,
            dados_relatorio["classificacoes"]
        )

        wb.save(caminho_relatorio)

    finally:

        wb.close()

# ==================================================
# VALIDAÇÃO DO RELATÓRIO
# ==================================================

def valores_equivalentes(valor_esperado, valor_excel):
    """Verifica se dois valores são equivalentes."""

    # Valores ausentes
    if pd.isna(valor_esperado):

        return valor_excel is None

    # Textos vazios
    if isinstance(valor_esperado, str):

        if valor_esperado == "":

            return valor_excel in (None, "")

        return (
            isinstance(valor_excel, str)
            and valor_esperado == valor_excel
        )

    # Valores numéricos
    if pd.api.types.is_number(valor_esperado):

        if not isinstance(valor_excel, (int, float)):
            return False

        if float(valor_esperado).is_integer():

            return valor_esperado == valor_excel

        return math.isclose(
            float(valor_esperado),
            float(valor_excel),
            rel_tol=1e-12,
            abs_tol=1e-12
        )

    return valor_esperado == valor_excel

def validar_tabela_exportada(
    ws,
    df_esperado,
    linha_cabecalho=1
):
    """Compara uma tabela do Excel com seu DataFrame."""

    total_colunas = len(df_esperado.columns)

    # Validação dos cabeçalhos
    for coluna, nome_esperado in enumerate(
        df_esperado.columns,
        start=1
    ):

        valor_excel = ws.cell(
            row=linha_cabecalho,
            column=coluna
        ).value

        if valor_excel != nome_esperado:

            raise ValueError(
                f"Cabeçalho incorreto na aba {ws.title}, "
                f"coluna {coluna}."
            )

    # Validação dos registros
    linhas_excel = ws.iter_rows(
        min_row=linha_cabecalho + 1,
        max_row=linha_cabecalho + len(df_esperado),
        min_col=1,
        max_col=total_colunas
    ) if not df_esperado.empty else []

    for linha_esperada, linha_excel in zip(
        df_esperado.itertuples(
            index=False,
            name=None
        ),
        linhas_excel,
        strict=True
    ):

        for valor_esperado, celula in zip(
            linha_esperada,
            linha_excel,
            strict=True
        ):

            if not valores_equivalentes(
                valor_esperado,
                celula.value
            ):

                raise ValueError(
                    f"Divergência na exportação: "
                    f"aba {ws.title}, "
                    f"célula {celula.coordinate}. "
                    f"Esperado: {valor_esperado!r}. "
                    f"Encontrado: {celula.value!r}."
                )

def validar_aba_detalhada(
    ws,
    df_esperado
):
    """Valida a estrutura e o conteúdo de uma aba."""

    total_linhas_esperado = len(df_esperado) + 1

    total_colunas_esperado = len(
        COLUNAS_RELATORIO
    )

    if ws.max_row != total_linhas_esperado:

        raise ValueError(
            f"Quantidade incorreta de linhas "
            f"na aba {ws.title}."
        )

    if ws.max_column != total_colunas_esperado:

        raise ValueError(
            f"Quantidade incorreta de colunas "
            f"na aba {ws.title}."
        )

    validar_tabela_exportada(
        ws,
        df_esperado
    )

    registros_ms = []

    # Validação do Registro MS
    if ws.max_row > 1:

        for (celula,) in ws.iter_rows(
            min_row=2,
            min_col=1,
            max_col=1
        ):

            registro = celula.value

            if (
                celula.data_type != "s"
                or not isinstance(registro, str)
                or len(registro) != 13
                or not registro.isascii()
                or not registro.isdigit()
            ):

                raise ValueError(
                    f"Registro MS inválido na aba "
                    f"{ws.title}, célula "
                    f"{celula.coordinate}."
                )

            registros_ms.append(registro)

    # Verifica duplicidades
    if len(registros_ms) != len(set(registros_ms)):

        raise ValueError(
            f"Registros MS duplicados "
            f"na aba {ws.title}."
        )

def validar_dados_relatorio(dados_relatorio):
    """Verifica a consistência dos dados preparados."""

    indicadores = dados_relatorio["indicadores"]

    classificacoes = dados_relatorio["classificacoes"]

    divergencias = dados_relatorio["divergencias"]

    completa = dados_relatorio["comparacao_completa"]

    resumo = indicadores.set_index(
        "Indicador"
    )["Resultado"]

    # Quantidade de medicamentos
    if len(completa) != resumo[
        "Total de medicamentos comparados"
    ]:

        raise ValueError(
            "Total de medicamentos comparados incorreto."
        )

    if len(divergencias) != resumo[
        "Medicamentos com divergência"
    ]:

        raise ValueError(
            "Total de medicamentos divergentes incorreto."
        )

    # Verifica as classificações
    if classificacoes["Medicamentos"].sum() != len(completa):

        raise ValueError(
            "Total das classificações inconsistente."
        )

    if not completa["Classificação"].isin(
        CLASSIFICACOES
    ).all():

        raise ValueError(
            "Existem classificações desconhecidas."
        )

    # Verifica as diferenças calculadas
    diferenca_calculada = (
        completa["Qtd. Sistema"]
        - completa["Qtd. SNGPC"]
    )

    if not diferenca_calculada.eq(
        completa["Diferença"]
    ).all():

        raise ValueError(
            "Existem diferenças de estoque inconsistentes."
        )

    if not completa["Diferença"].abs().eq(
        completa["Diferença absoluta"]
    ).all():

        raise ValueError(
            "Existem diferenças absolutas inconsistentes."
        )

    # Verifica os medicamentos divergentes
    divergencias_esperadas = (
        completa.loc[
            completa["Diferença"].ne(0)
        ]
        .sort_values(
            ["Diferença absoluta", "Registro MS"],
            ascending=[False, True]
        )
        .reset_index(drop=True)
    )

    try:

        pd.testing.assert_frame_equal(
            divergencias,
            divergencias_esperadas,
            check_dtype=False,
            check_exact=True
        )

    except AssertionError as erro:

        raise ValueError(
            "A aba Divergências não corresponde "
            "à comparação completa."
        ) from erro

    # Validação dos totais
    totais = {
        "Quantidade total Sistema": (
            completa["Qtd. Sistema"].sum()
        ),

        "Quantidade total SNGPC": (
            completa["Qtd. SNGPC"].sum()
        ),

        "Diferença líquida": (
            completa["Diferença"].sum()
        ),

        "Diferença absoluta total": (
            completa["Diferença absoluta"].sum()
        ),

        "Medicamentos sem divergência": (
            completa["Diferença"].eq(0).sum()
        )
    }

    for indicador, valor in totais.items():

        if not math.isclose(
            float(resumo[indicador]),
            float(valor),
            rel_tol=1e-12,
            abs_tol=1e-12
        ):

            raise ValueError(
                f"Indicador inconsistente: {indicador}."
            )

def validar_relatorio_excel(
    caminho_relatorio,
    dados_relatorio
):
    """Valida o conteúdo do relatório gerado."""

    wb = load_workbook(
        caminho_relatorio,
        read_only=True,
        data_only=False
    )

    try:

        # Verifica os nomes e a ordem das abas
        if wb.sheetnames != ABAS_RELATORIO:

            raise ValueError(
                "Estrutura de planilhas incorreta."
            )

        ws_resumo = wb[ABA_RESUMO]

        # Validação dos indicadores
        validar_tabela_exportada(
            ws_resumo,
            dados_relatorio["indicadores"],
            LINHA_INDICADORES
        )

        # Validação das classificações
        validar_tabela_exportada(
            ws_resumo,
            dados_relatorio["classificacoes"],
            LINHA_CLASSIFICACOES
        )

        # Validação dos alertas
        validar_tabela_exportada(
            ws_resumo,
            dados_relatorio["alertas"],
            LINHA_ALERTAS
        )

        # Validação da aba Divergências
        validar_aba_detalhada(
            wb[ABA_DIVERGENCIAS],
            dados_relatorio["divergencias"]
        )

        # Validação da comparação completa
        validar_aba_detalhada(
            wb[ABA_COMPARACAO],
            dados_relatorio["comparacao_completa"]
        )

        # Verifica a ausência de fórmulas inesperadas
        for ws in wb.worksheets:

            for linha in ws.iter_rows():

                for celula in linha:

                    if celula.data_type == "f":

                        raise ValueError(
                            f"Fórmula inesperada na aba "
                            f"{ws.title}, célula "
                            f"{celula.coordinate}."
                        )

    finally:

        wb.close()

    return True

# ==================================================
# FUNÇÃO PRINCIPAL
# ==================================================

def gerar_relatorio(
    df_comparacao,
    df_divergencias,
    resumo,
    caminho_relatorio,
    sobrescrever=False,
    arquivos_origem=()
):
    """Gera, formata e valida o relatório Excel."""

    caminho_destino = validar_caminho_relatorio(
        caminho_relatorio,
        sobrescrever=sobrescrever
    ).resolve()

    # Protege os inventários originais
    for arquivo in arquivos_origem:

        caminho_origem = Path(arquivo).resolve()

        mesmo_arquivo = (
            caminho_destino == caminho_origem
        )

        if (
            caminho_destino.exists()
            and caminho_origem.exists()
        ):

            mesmo_arquivo = (
                mesmo_arquivo
                or caminho_destino.samefile(
                    caminho_origem
                )
            )

        if mesmo_arquivo:

            raise ValueError(
                "O relatório não pode substituir "
                "um dos inventários originais."
            )

    # Prepara os dados
    dados_relatorio = preparar_dados_relatorio(
        df_comparacao,
        df_divergencias,
        resumo
    )

    # Valida os dados antes da exportação
    validar_dados_relatorio(dados_relatorio)

    try:

        # Cria um diretório temporário
        with TemporaryDirectory(
            prefix="sngpc_",
            dir=caminho_destino.parent
        ) as pasta_temporaria:

            caminho_temporario = (
                Path(pasta_temporaria)
                / NOME_RELATORIO
            )

            # Exporta os dados
            exportar_relatorio_excel(
                dados_relatorio,
                caminho_temporario
            )

            # Aplica a formatação
            formatar_relatorio_excel(
                caminho_temporario,
                dados_relatorio
            )

            # Valida o Excel gerado
            validar_relatorio_excel(
                caminho_temporario,
                dados_relatorio
            )

            # Publica o arquivo definitivo
            if sobrescrever:

                os.replace(
                    caminho_temporario,
                    caminho_destino
                )

            else:

                # Cria o destino sem substituir
                # um arquivo existente
                os.link(
                    caminho_temporario,
                    caminho_destino
                )

    except PermissionError as erro:

        raise PermissionError(
            "Não foi possível salvar o relatório. "
            "Verifique se o arquivo está aberto no Excel "
            "ou se você possui permissão de gravação."
        ) from erro

    return caminho_destino