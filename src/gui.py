import os
import threading
import queue

from pathlib import Path
from tkinter import filedialog, messagebox

import customtkinter as ctk

from src.report_generator import NOME_RELATORIO
from src.controller import executar_comparacao
from src.error_handler import tratar_erro, registrar_informacao, registrar_aviso

# ==================================================
# CONFIGURAÇÕES VISUAIS
# ==================================================

PASTA_PROJETO = Path(__file__).resolve().parent.parent

PASTA_ASSETS = PASTA_PROJETO / "assets"

CAMINHO_ICONE = PASTA_ASSETS / "icon.ico"

TITULO_APLICACAO = "Validador de Inventários SNGPC"
VERSAO_APLICACAO = "1.0.0"

LARGURA_JANELA = 1000
ALTURA_JANELA = 740

LARGURA_MINIMA = 800
ALTURA_MINIMA = 600

COR_PRINCIPAL = "#217346"
COR_HOVER = "#185C37"

COR_FUNDO = "#F4F6F8"
COR_CARD = "#FFFFFF"

COR_TEXTO = "#334155"
COR_TEXTO_SECUNDARIO = "#64748B"

COR_SUCESSO = "#217346"
COR_ERRO = "#B91C1C"

COR_BORDA = "#E2E8F0"
COR_DESABILITADO = "#E2E8F0"
COR_TEXTO_DESABILITADO = "#64748B"
COR_POSITIVO = "#1D4ED8"

FONTE_PADRAO = "Segoe UI"

# Configurações de processamento
INTERVALO_VERIFICACAO_FILA = 100

class ValidadorApp(ctk.CTk):

    def __init__(self):
        """Inicializa a interface gráfica."""

        super().__init__()

        self.configurar_janela()

        self.criar_variaveis()

        self.criar_interface()

        self.configurar_eventos()

        self.atualizar_estado_comparacao()

        registrar_informacao("Aplicação iniciada.")


    def configurar_janela(self):
        """Configura as propriedades da janela."""

        self.title(TITULO_APLICACAO)
        self.configurar_icone()

        # Reserva espaço para a barra de tarefas e decoração da janela.
        # Converte pixels físicos para unidades lógicas do CustomTkinter.
        escala = self._get_window_scaling()
        tela_largura = self.winfo_screenwidth()
        tela_altura = self.winfo_screenheight()
        largura = min(LARGURA_JANELA, max(1, int((tela_largura - 40) / escala)))
        altura = min(ALTURA_JANELA, max(1, int((tela_altura - 100) / escala)))
        x = max(0, int((tela_largura - largura * escala) / 2))
        y = max(0, int((tela_altura - 60 - altura * escala) / 2))
        self.minsize(min(LARGURA_MINIMA, largura), min(ALTURA_MINIMA, altura))
        self.geometry(f"{largura}x{altura}+{x}+{y}")

        self.configure(
            fg_color=COR_FUNDO
        )

        self.grid_columnconfigure(
            0,
            weight=1
        )

        self.grid_rowconfigure(
            0,
            weight=1
        )


    def criar_variaveis(self):
        """Inicializa as variáveis da interface."""

        self.caminho_pdf = ctk.StringVar(value="")

        self.caminho_excel = ctk.StringVar(value="")

        self.caminho_relatorio = ctk.StringVar(value="")

        self.status = ctk.StringVar(
            value="Aguardando seleção dos arquivos..."
        )

        self.indicadores = {
            "total_medicamentos": ctk.StringVar(value="—"),
            "total_sem_divergencia": ctk.StringVar(value="—"),
            "total_divergentes": ctk.StringVar(value="—"),
            "quantidade_sistema": ctk.StringVar(value="—"),
            "quantidade_sngpc": ctk.StringVar(value="—"),
            "diferenca_liquida": ctk.StringVar(value="—")
        }

        self.processando = False

        self.resultado_processamento = None

        self.relatorio_gerado = None

        self.fila_processamento = queue.Queue()

        self.thread_processamento = None

    def criar_interface(self):
        """Organiza os componentes da aplicação."""

        self.container = ctk.CTkScrollableFrame(
            master=self,
            fg_color=COR_FUNDO,
            corner_radius=0
        )

        self.container.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=20,
            pady=10
        )

        self.container.grid_columnconfigure(
            0,
            weight=1
        )

        self.criar_cabecalho()

        self.criar_secao_arquivos()

        self.criar_secao_resultados()

        self.criar_rodape()

    def criar_cabecalho(self):
        """Cria o cabeçalho da aplicação."""

        frame = ctk.CTkFrame(
            master=self.container,
            fg_color="transparent"
        )

        frame.grid(
            row=0,
            column=0,
            sticky="ew",
            pady=(0, 2)
        )

        frame.grid_columnconfigure(
            0,
            weight=1
        )

        titulo = ctk.CTkLabel(
            master=frame,
            text=TITULO_APLICACAO,
            font=ctk.CTkFont(
                family=FONTE_PADRAO,
                size=25,
                weight="bold"
            ),
            text_color=COR_PRINCIPAL
        )

        titulo.grid(
            row=0,
            column=0,
            pady=(0, 1)
        )

        subtitulo = ctk.CTkLabel(
            master=frame,
            text=(
                "Compare seus inventários "
                "de forma rápida e segura"
            ),
            font=ctk.CTkFont(
                family=FONTE_PADRAO,
                size=12
            ),
            text_color=COR_TEXTO_SECUNDARIO
        )

        subtitulo.grid(
            row=1,
            column=0
        )

    def criar_campo_arquivo(
        self,
        master,
        linha,
        titulo,
        variavel,
        placeholder,
        texto_botao
    ):
        """Cria um campo de seleção de arquivo."""

        label = ctk.CTkLabel(
            master=master,
            text=titulo,
            font=ctk.CTkFont(
                family=FONTE_PADRAO,
                size=13,
                weight="bold"
            ),
            text_color=COR_TEXTO
        )

        label.grid(
            row=linha,
            column=0,
            columnspan=2,
            sticky="w",
            padx=20,
            pady=(1, 1)
        )

        campo = ctk.CTkEntry(
            master=master,
            textvariable=variavel,
            placeholder_text=placeholder,
            height=30,
            corner_radius=8,
            border_width=1,
            border_color=COR_BORDA,
            fg_color=COR_FUNDO,
            text_color=COR_TEXTO
        )

        campo.grid(
            row=linha + 1,
            column=0,
            sticky="ew",
            padx=(20, 10),
            pady=(0, 3)
        )

        botao = ctk.CTkButton(
            master=master,
            text=texto_botao,
            width=125,
            height=30,
            corner_radius=8,
            fg_color=COR_PRINCIPAL,
            hover_color=COR_HOVER,
            font=ctk.CTkFont(
                family=FONTE_PADRAO,
                size=13
            )
        )

        botao.grid(
            row=linha + 1,
            column=1,
            padx=(0, 20),
            pady=(0, 3)
        )

        return campo, botao

    def criar_secao_arquivos(self):
        """Cria a seção de seleção dos arquivos."""

        frame = ctk.CTkFrame(
            master=self.container,
            fg_color=COR_CARD,
            corner_radius=12,
            border_width=1,
            border_color=COR_BORDA
        )

        frame.grid(
            row=1,
            column=0,
            sticky="ew",
            pady=(0, 7)
        )

        frame.grid_columnconfigure(
            0,
            weight=1
        )

        titulo = ctk.CTkLabel(
            master=frame,
            text="Arquivos de origem",
            font=ctk.CTkFont(
                family=FONTE_PADRAO,
                size=16,
                weight="bold"
            ),
            text_color=COR_TEXTO
        )

        titulo.grid(
            row=0,
            column=0,
            columnspan=2,
            sticky="w",
            padx=20,
            pady=(5, 1)
        )

        # Inventário SNGPC
        self.campo_pdf, self.botao_pdf = (
            self.criar_campo_arquivo(
                master=frame,
                linha=1,
                titulo="Inventário SNGPC (PDF)",
                variavel=self.caminho_pdf,
                placeholder="Selecione o inventário SNGPC",
                texto_botao="Selecionar"
            )
        )

        # Inventário Sistema
        self.campo_excel, self.botao_excel = (
            self.criar_campo_arquivo(
                master=frame,
                linha=3,
                titulo="Inventário Sistema (Excel)",
                variavel=self.caminho_excel,
                placeholder="Selecione o inventário Sistema",
                texto_botao="Selecionar"
            )
        )

        # Separador
        separador = ctk.CTkFrame(
            master=frame,
            height=1,
            fg_color=COR_BORDA
        )

        separador.grid(
            row=5,
            column=0,
            columnspan=2,
            sticky="ew",
            padx=20,
            pady=2
        )

        # Destino do relatório
        self.campo_relatorio, self.botao_relatorio = (
            self.criar_campo_arquivo(
                master=frame,
                linha=6,
                titulo="Destino do relatório",
                variavel=self.caminho_relatorio,
                placeholder="Selecione o destino do relatório",
                texto_botao="Salvar como"
            )
        )

        # Botão de comparação
        self.botao_comparar = ctk.CTkButton(
            master=frame,
            text="Comparar inventários",
            height=34,
            corner_radius=8,
            fg_color=COR_PRINCIPAL,
            hover_color=COR_HOVER,
            font=ctk.CTkFont(
                family=FONTE_PADRAO,
                size=15,
                weight="bold"
            )
        )

        self.botao_comparar.grid(
            row=8,
            column=0,
            columnspan=2,
            sticky="ew",
            padx=20,
            pady=(3, 5)
        )

        # Barra de progresso
        self.barra_progresso = ctk.CTkProgressBar(
            master=frame,
            height=6,
            progress_color=COR_PRINCIPAL,
            fg_color=COR_BORDA
        )

        self.barra_progresso.grid(
            row=9,
            column=0,
            columnspan=2,
            sticky="ew",
            padx=20,
            pady=(0, 2)
        )

        self.barra_progresso.set(0)

        # Status do processamento
        self.label_status = ctk.CTkLabel(
            master=frame,
            textvariable=self.status,
            font=ctk.CTkFont(
                family=FONTE_PADRAO,
                size=12
            ),
            text_color=COR_TEXTO_SECUNDARIO
        )

        self.label_status.grid(
            row=10,
            column=0,
            columnspan=2,
            sticky="w",
            padx=20,
            pady=(0, 5)
        )

    def criar_card_indicador(
        self,
        master,
        linha,
        coluna,
        titulo,
        variavel,
        cor=COR_TEXTO
    ):
        """Cria um card de indicador."""

        card = ctk.CTkFrame(
            master=master,
            fg_color=COR_FUNDO,
            corner_radius=10,
            height=65
        )

        card.grid(
            row=linha,
            column=coluna,
            sticky="nsew",
            padx=6,
            pady=3
        )

        card.grid_columnconfigure(
            0,
            weight=1
        )

        valor = ctk.CTkLabel(
            master=card,
            textvariable=variavel,
            font=ctk.CTkFont(
                family=FONTE_PADRAO,
                size=25,
                weight="bold"
            ),
            text_color=cor
        )

        valor.grid(
            row=0,
            column=0,
            padx=10,
            pady=(2, 0)
        )

        descricao = ctk.CTkLabel(
            master=card,
            text=titulo,
            font=ctk.CTkFont(
                family=FONTE_PADRAO,
                size=12
            ),
            text_color=COR_TEXTO_SECUNDARIO
        )

        descricao.grid(
            row=1,
            column=0,
            padx=10,
            pady=(0, 2)
        )

        return valor

    def criar_secao_resultados(self):
        """Cria a seção de resultados da comparação."""

        frame = ctk.CTkFrame(
            master=self.container,
            fg_color=COR_CARD,
            corner_radius=12,
            border_width=1,
            border_color=COR_BORDA
        )

        frame.grid(
            row=2,
            column=0,
            sticky="ew",
            pady=(0, 5)
        )

        frame.grid_columnconfigure(
            0,
            weight=1
        )

        titulo = ctk.CTkLabel(
            master=frame,
            text="Resultado da comparação",
            font=ctk.CTkFont(
                family=FONTE_PADRAO,
                size=16,
                weight="bold"
            ),
            text_color=COR_TEXTO
        )

        titulo.grid(
            row=0,
            column=0,
            sticky="w",
            padx=20,
            pady=(5, 2)
        )

        # Container dos indicadores
        frame_indicadores = ctk.CTkFrame(
            master=frame,
            fg_color="transparent"
        )

        frame_indicadores.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=14,
            pady=(0, 3)
        )

        for coluna in range(3):

            frame_indicadores.grid_columnconfigure(
                coluna,
                weight=1,
                uniform="indicadores"
            )

        configuracoes = [
            (
                "Medicamentos",
                "total_medicamentos",
                COR_TEXTO
            ),
            (
                "Sem divergência",
                "total_sem_divergencia",
                COR_SUCESSO
            ),
            (
                "Com divergência",
                "total_divergentes",
                COR_ERRO
            ),
            (
                "Qtd. Sistema",
                "quantidade_sistema",
                COR_TEXTO
            ),
            (
                "Qtd. SNGPC",
                "quantidade_sngpc",
                COR_TEXTO
            ),
            (
                "Diferença líquida",
                "diferenca_liquida",
                COR_TEXTO
            )
        ]

        for indice, configuracao in enumerate(
            configuracoes
        ):

            titulo, chave, cor = configuracao

            linha = indice // 3

            coluna = indice % 3

            label_valor = self.criar_card_indicador(
                master=frame_indicadores,
                linha=linha,
                coluna=coluna,
                titulo=titulo,
                variavel=self.indicadores[chave],
                cor=cor
            )
            if chave == "diferenca_liquida":
                self.label_diferenca_liquida = label_valor

        # Container dos botões
        frame_botoes = ctk.CTkFrame(
            master=frame,
            fg_color="transparent"
        )

        frame_botoes.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=20,
            pady=(0, 7)
        )

        frame_botoes.grid_columnconfigure(
            (0, 1),
            weight=1,
            uniform="botoes"
        )

        self.botao_abrir_relatorio = ctk.CTkButton(
            master=frame_botoes,
            text="Abrir relatório",
            height=30,
            fg_color=COR_PRINCIPAL,
            hover_color=COR_HOVER,
            state="disabled"
        )

        self.botao_abrir_relatorio.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=(0, 5)
        )

        self.botao_abrir_pasta = ctk.CTkButton(
            master=frame_botoes,
            text="Abrir pasta",
            height=30,
            fg_color=COR_PRINCIPAL,
            hover_color=COR_HOVER,
            state="disabled"
        )

        self.botao_abrir_pasta.grid(
            row=0,
            column=1,
            sticky="ew",
            padx=(5, 0)
        )

    def criar_rodape(self):
        """Cria o rodapé da aplicação."""

        rodape = ctk.CTkLabel(
            master=self.container,
            text=(
                f"{TITULO_APLICACAO} "
                f"| v{VERSAO_APLICACAO}"
            ),
            font=ctk.CTkFont(
                family=FONTE_PADRAO,
                size=11
            ),
            text_color=COR_TEXTO_SECUNDARIO
        )

        rodape.grid(
            row=3,
            column=0,
            pady=(0, 3)
        )

    def selecionar_pdf(self):
        """Abre a janela de seleção do inventário SNGPC."""

        caminho = filedialog.askopenfilename(
            parent=self,
            title="Selecionar inventário SNGPC",
            filetypes=[
                ("Arquivos PDF", "*.pdf")
            ]
        )

        if not caminho:
            return

        self.caminho_pdf.set(caminho)

        self.sugerir_destino_relatorio()

    def selecionar_excel(self):
        """Abre a janela de seleção do inventário Sistema."""

        caminho = filedialog.askopenfilename(
            parent=self,
            title="Selecionar inventário Sistema",
            filetypes=[
                ("Arquivos Excel", "*.xlsx")
            ]
        )

        if not caminho:
            return

        self.caminho_excel.set(caminho)

        self.sugerir_destino_relatorio()

    def sugerir_destino_relatorio(self):
        """Sugere um destino padrão para o relatório."""

        if self.caminho_relatorio.get().strip():
            return

        if not self.caminho_pdf.get().strip():
            return

        if not self.caminho_excel.get().strip():
            return

        caminho_excel = Path(
            self.caminho_excel.get()
        )

        pasta_destino = caminho_excel.parent

        caminho_relatorio = (
            pasta_destino / NOME_RELATORIO
        )

        self.caminho_relatorio.set(
            str(caminho_relatorio)
        )

    def selecionar_destino_relatorio(self):
        """Permite escolher o destino e nome do relatório."""

        destino_atual = (
            self.caminho_relatorio.get().strip()
        )

        if destino_atual:

            caminho_atual = Path(destino_atual)

            pasta_inicial = caminho_atual.parent

            nome_inicial = caminho_atual.name

        elif self.caminho_excel.get().strip():

            pasta_inicial = Path(
                self.caminho_excel.get()
            ).parent

            nome_inicial = NOME_RELATORIO

        else:

            pasta_inicial = Path.home()

            nome_inicial = NOME_RELATORIO

        caminho = filedialog.asksaveasfilename(
            parent=self,
            title="Salvar relatório de divergências",
            initialdir=str(pasta_inicial),
            initialfile=nome_inicial,
            defaultextension=".xlsx",
            confirmoverwrite=False,
            filetypes=[
                ("Arquivos Excel", "*.xlsx")
            ]
        )

        if not caminho:
            return

        self.caminho_relatorio.set(caminho)

    def estilizar_botao(self, botao, estado, **opcoes):
        """Aplica cores coerentes com o estado e a função do botão."""
        contorno = botao is self.botao_abrir_pasta
        habilitado = estado == "normal"
        botao.configure(
            state=estado,
            fg_color=(COR_CARD if contorno else COR_PRINCIPAL) if habilitado else COR_DESABILITADO,
            text_color=COR_PRINCIPAL if contorno else COR_CARD,
            text_color_disabled=COR_TEXTO_DESABILITADO,
            hover_color=COR_FUNDO if contorno else COR_HOVER,
            border_width=1 if contorno and habilitado else 0,
            border_color=COR_PRINCIPAL,
            **opcoes
        )

    def atualizar_estado_comparacao(self, *args):
        """Atualiza o estado da interface após alterações."""

        if self.processando:

            self.estilizar_botao(self.botao_comparar, estado="disabled"
            )

            return

        # Limpa os resultados da comparação anterior
        self.limpar_resultados()

        # Restaura a cor padrão do status
        self.label_status.configure(
            text_color=COR_TEXTO_SECUNDARIO
        )

        caminhos = [
            self.caminho_pdf.get().strip(),
            self.caminho_excel.get().strip(),
            self.caminho_relatorio.get().strip()
        ]

        if all(caminhos):

            self.estilizar_botao(self.botao_comparar, estado="normal"
            )

            self.status.set(
                "Tudo pronto para iniciar a comparação."
            )

        else:

            self.estilizar_botao(self.botao_comparar, estado="disabled"
            )

            self.status.set(
                "Aguardando seleção dos arquivos..."
            )

    def validar_caminhos(self):
        """Valida os caminhos informados na interface."""

        caminhos = [
            self.caminho_pdf.get().strip(),
            self.caminho_excel.get().strip(),
            self.caminho_relatorio.get().strip()
        ]

        if not all(caminhos):

            raise ValueError(
                "Informe todos os arquivos necessários."
            )

        caminho_pdf = Path(
            caminhos[0]
        ).expanduser().resolve()

        caminho_excel = Path(
            caminhos[1]
        ).expanduser().resolve()

        caminho_relatorio = Path(
            caminhos[2]
        ).expanduser().resolve()

        # Validação do PDF
        if not caminho_pdf.is_file():

            raise FileNotFoundError(
                "O inventário SNGPC não foi encontrado."
            )

        if caminho_pdf.suffix.lower() != ".pdf":

            raise ValueError(
                "O inventário SNGPC deve estar "
                "no formato PDF."
            )

        # Validação do Excel
        if not caminho_excel.is_file():

            raise FileNotFoundError(
                "O inventário Sistema não foi encontrado."
            )

        if caminho_excel.suffix.lower() != ".xlsx":

            raise ValueError(
                "O inventário Sistema deve estar "
                "no formato XLSX."
            )

        # Validação do relatório
        if caminho_relatorio.suffix.lower() != ".xlsx":

            raise ValueError(
                "O relatório deve possuir "
                "a extensão .xlsx."
            )

        if caminho_relatorio.exists():

            if not caminho_relatorio.is_file():

                raise ValueError(
                    "O destino informado não é um arquivo."
                )

        # Proteção dos arquivos originais
        for origem in (caminho_pdf, caminho_excel):

            mesmo_arquivo = (
                caminho_relatorio == origem
            )

            if caminho_relatorio.exists():

                mesmo_arquivo = (
                    mesmo_arquivo
                    or caminho_relatorio.samefile(origem)
                )

            if mesmo_arquivo:

                raise ValueError(
                    "O relatório não pode substituir "
                    "um dos inventários originais."
                )

        return (
            caminho_pdf,
            caminho_excel,
            caminho_relatorio
        )

    def iniciar_comparacao(self):
        """Inicia a comparação em segundo plano."""

        if self.processando:
            return

        # Validação dos caminhos
        try:

            (
                caminho_pdf,
                caminho_excel,
                caminho_relatorio
            ) = self.validar_caminhos()

        except (ValueError, OSError) as erro:

            self.exibir_erro(erro, "Validação dos caminhos")

            return

        # Confirmação de sobrescrita
        sobrescrever = False

        if caminho_relatorio.exists():

            confirmar = messagebox.askyesno(
                title="Relatório existente",
                message=(
                    "Já existe um relatório com esse nome.\n\n"
                    f"{caminho_relatorio}\n\n"
                    "Deseja substituir o arquivo?"
                ),
                parent=self
            )

            if not confirmar:
                return

            sobrescrever = True

        # Preparação da interface
        registrar_informacao("Iniciando uma nova comparação de inventários.")

        self.limpar_resultados()

        self.definir_estado_processamento(True)

        self.status.set(
            "Iniciando processamento..."
        )

        self.label_status.configure(
            text_color=COR_TEXTO_SECUNDARIO
        )

        # Inicializa uma nova fila
        self.fila_processamento = queue.Queue()

        # Criação da thread secundária
        self.thread_processamento = threading.Thread(
            target=self.executar_em_segundo_plano,
            args=(
                caminho_pdf,
                caminho_excel,
                caminho_relatorio,
                sobrescrever
            ),
            name="ProcessamentoSNGPC",
            daemon=False
        )

        # Inicia o processamento
        try:

            self.thread_processamento.start()

        except RuntimeError as erro:

            self.finalizar_com_erro(erro)

            return

        # Inicia o monitoramento da fila
        self.after(
            INTERVALO_VERIFICACAO_FILA,
            self.verificar_fila_processamento
        )

    def configurar_eventos(self):
        """Conecta os componentes às suas funcionalidades."""

        self.botao_pdf.configure(
            command=self.selecionar_pdf
        )

        self.botao_excel.configure(
            command=self.selecionar_excel
        )

        self.botao_relatorio.configure(
            command=self.selecionar_destino_relatorio
        )

        self.botao_comparar.configure(
            command=self.iniciar_comparacao
        )

        self.botao_abrir_relatorio.configure(command=self.abrir_relatorio)
        self.botao_abrir_pasta.configure(command=self.abrir_pasta_relatorio)

        # Monitora alterações nos campos
        self.caminho_pdf.trace_add(
            "write",
            self.atualizar_estado_comparacao
        )

        self.caminho_excel.trace_add(
            "write",
            self.atualizar_estado_comparacao
        )

        self.caminho_relatorio.trace_add(
            "write",
            self.atualizar_estado_comparacao
        )

        self.protocol(
            "WM_DELETE_WINDOW",
            self.fechar_aplicacao
        )

    def definir_estado_processamento(self, processando):
        """Controla os componentes durante o processamento."""

        self.processando = processando

        estado = (
            "disabled"
            if processando
            else "normal"
        )

        componentes = [
            self.campo_pdf,
            self.campo_excel,
            self.campo_relatorio,
            self.botao_pdf,
            self.botao_excel,
            self.botao_relatorio
        ]

        for componente in componentes:

            if componente in (self.botao_pdf, self.botao_excel, self.botao_relatorio):
                self.estilizar_botao(componente, estado)
            else:
                componente.configure(state=estado)

        if processando:

            self.estilizar_botao(self.botao_comparar, estado="disabled",
                text="Processando..."
            )

        else:

            self.estilizar_botao(self.botao_comparar,
                text="Comparar inventários",
                estado=(
                    "normal"
                    if all([
                        self.caminho_pdf.get().strip(),
                        self.caminho_excel.get().strip(),
                        self.caminho_relatorio.get().strip()
                    ])
                    else "disabled"
                )
            )

    def limpar_resultados(self):
        """Limpa os resultados da comparação anterior."""

        self.resultado_processamento = None

        self.relatorio_gerado = None

        for indicador in self.indicadores.values():

            indicador.set("—")

        self.label_diferenca_liquida.configure(text_color=COR_TEXTO)
        self.barra_progresso.set(0)

        self.estilizar_botao(self.botao_abrir_relatorio, estado="disabled"
        )

        self.estilizar_botao(self.botao_abrir_pasta, estado="disabled"
        )

    def atualizar_progresso(
        self,
        percentual,
        mensagem
    ):
        """Atualiza a barra de progresso e o status."""

        self.barra_progresso.set(percentual)

        self.status.set(mensagem)

    def executar_em_segundo_plano(
        self,
        caminho_pdf,
        caminho_excel,
        caminho_relatorio,
        sobrescrever
    ):
        """Executa a comparação em uma thread secundária."""

        try:

            resultado = executar_comparacao(
                caminho_pdf=caminho_pdf,
                caminho_excel=caminho_excel,
                caminho_relatorio=caminho_relatorio,
                sobrescrever=sobrescrever,
                callback_progresso=self.enviar_progresso
            )

            self.fila_processamento.put(
                ("sucesso", resultado)
            )

        except Exception as erro:

            self.fila_processamento.put(
                ("erro", erro)
        )
    
    def enviar_progresso(
        self,
        percentual,
        mensagem
    ):
        """Envia informações de progresso para a fila."""

        self.fila_processamento.put(
            (
                "progresso",
                percentual,
                mensagem
            )
        )

    def finalizar_com_sucesso(self, resultado):
        """Finaliza o processamento com sucesso."""
        self.resultado_processamento = resultado
        self.relatorio_gerado = Path(resultado["caminho_relatorio"])
        self.atualizar_indicadores(resultado["resumo"])
        self.barra_progresso.set(1)
        self.status.set("Relatório gerado com sucesso!")
        self.label_status.configure(text_color=COR_SUCESSO)
        self.definir_estado_processamento(False)
        self.estilizar_botao(self.botao_abrir_relatorio, estado="normal")
        self.estilizar_botao(self.botao_abrir_pasta, estado="normal")
        registrar_informacao("Comparação concluída com sucesso.")


    def finalizar_com_erro(self, erro):
        """Finaliza o processamento em caso de erro."""
        self.limpar_resultados()
        self.status.set("Erro durante o processamento.")
        self.label_status.configure(text_color=COR_ERRO)
        self.definir_estado_processamento(False)
        self.exibir_erro(erro, "Processamento dos inventários")

    def verificar_fila_processamento(self):
        """Verifica as mensagens da thread secundária."""

        try:

            while True:

                mensagem = (
                    self.fila_processamento.get_nowait()
                )

                tipo = mensagem[0]

                if tipo == "progresso":

                    percentual = mensagem[1]

                    descricao = mensagem[2]

                    self.atualizar_progresso(
                        percentual,
                        descricao
                    )

                elif tipo == "sucesso":

                    resultado = mensagem[1]

                    self.finalizar_com_sucesso(
                        resultado
                    )

                    return

                elif tipo == "erro":

                    erro = mensagem[1]

                    self.finalizar_com_erro(
                        erro
                    )

                    return

        except queue.Empty:

            pass

        if self.processando:

            self.after(
                INTERVALO_VERIFICACAO_FILA,
                self.verificar_fila_processamento
            )

    def fechar_aplicacao(self):
        """Controla o encerramento da aplicação."""

        if self.processando:

            registrar_aviso("Tentativa de encerramento durante o processamento.")

            messagebox.showwarning(
                title="Processamento em andamento",
                message=(
                    "Existe uma comparação em andamento.\n\n"
                    "Aguarde a conclusão do processamento "
                    "antes de fechar a aplicação."
                ),
                parent=self
            )

            return

        registrar_informacao("Aplicação encerrada.")
        self.destroy()

    def formatar_numero(self, valor, exibir_sinal=False):
        """Formata valores numéricos no padrão brasileiro."""
        valor = float(valor)
        if valor.is_integer():
            texto = f"{int(valor):,}"
        else:
            texto = f"{valor:,.8f}".rstrip("0").rstrip(".")
        texto = texto.translate(str.maketrans({",": ".", ".": ","}))
        if exibir_sinal and valor > 0:
            texto = f"+{texto}"
        return texto

    def atualizar_indicadores(self, resumo):
        """Preenche os indicadores com os resultados."""
        for chave, variavel in self.indicadores.items():
            variavel.set(self.formatar_numero(
                resumo[chave], exibir_sinal=(chave == "diferenca_liquida")
            ))

        diferenca = resumo["diferenca_liquida"]
        cor = COR_POSITIVO if diferenca > 0 else COR_ERRO if diferenca < 0 else COR_SUCESSO
        self.label_diferenca_liquida.configure(text_color=cor)

    def abrir_relatorio(self):
        """Solicita a abertura do relatório Excel."""

        if self.relatorio_gerado is None:
            return

        try:

            caminho = Path(self.relatorio_gerado)

            if not caminho.is_file():

                self.estilizar_botao(self.botao_abrir_relatorio, estado="disabled"
                )

                self.status.set(
                    "O relatório gerado não está mais disponível."
                )

                self.label_status.configure(
                    text_color=COR_ERRO
                )

                raise FileNotFoundError(
                    "O relatório foi removido, movido "
                    "ou não está acessível."
                )

            os.startfile(str(caminho))

            registrar_informacao(
                "Solicitada a abertura do relatório Excel."
            )

        except OSError as erro:

            self.exibir_erro(
                erro,
                "Abertura do relatório"
            )

    def abrir_pasta_relatorio(self):
        """Solicita a abertura da pasta de destino."""
        if self.relatorio_gerado is None:
            return
        try:
            pasta = Path(self.relatorio_gerado).parent
            if not pasta.is_dir():
                raise FileNotFoundError("A pasta do relatório não foi encontrada.")
            os.startfile(str(pasta))
            registrar_informacao("Solicitada a abertura da pasta do relatório.")
        except OSError as erro:
            self.exibir_erro(erro, "Abertura da pasta do relatório")

    def exibir_erro(self, erro, contexto):
        """Exibe uma mensagem de erro padronizada."""
        resultado = tratar_erro(erro, contexto)
        messagebox.showerror(
            title=resultado["titulo"],
            message=resultado["mensagem"],
            detail=f"Detalhes técnicos:\n{resultado['detalhes']}",
            parent=self
        )

    def configurar_icone(self):
        """Configura o ícone personalizado da aplicação."""

        if not CAMINHO_ICONE.is_file():

            registrar_aviso(
                "Ícone da aplicação não encontrado."
            )

            return

        try:

            self.iconbitmap(str(CAMINHO_ICONE))

        except Exception as erro:

            registrar_aviso(
                f"Não foi possível configurar o ícone: {erro}"
        )
