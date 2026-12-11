import logging
import os
import sys
from pathlib import Path
from logging.handlers import RotatingFileHandler

PASTA_PROJETO = Path(__file__).resolve().parent.parent

def obter_pasta_logs():
    """Define a pasta de logs conforme o ambiente de execução."""

    if getattr(sys, "frozen", False):
        pasta_local = Path(
            os.environ.get("LOCALAPPDATA")
            or Path.home() / "AppData" / "Local"
        )

        return pasta_local / "ValidadorSNGPC" / "logs"

    return PASTA_PROJETO / "logs"


PASTA_LOGS = obter_pasta_logs()
ARQUIVO_LOG = PASTA_LOGS / "validador_sngpc.log"
NOME_LOGGER = 'validador_sngpc'
TAMANHO_MAXIMO_LOG = 5 * 1024 * 1024
TOTAL_BACKUPS_LOG = 3


def configurar_logger():
    """Configura o registro local de logs com rotação."""
    logger = logging.getLogger(NOME_LOGGER)
    logger.setLevel(logging.INFO)
    logger.propagate = False
    if logger.handlers:
        return logger
    formato = logging.Formatter(
        '%(asctime)s | %(levelname)s | %(threadName)s | %(message)s',
        datefmt='%d/%m/%Y %H:%M:%S'
    )
    try:
        PASTA_LOGS.mkdir(parents=True, exist_ok=True)
        handler = RotatingFileHandler(
            ARQUIVO_LOG, maxBytes=TAMANHO_MAXIMO_LOG,
            backupCount=TOTAL_BACKUPS_LOG, encoding='utf-8'
        )
    except OSError:
        handler = logging.StreamHandler()
    handler.setFormatter(formato)
    logger.addHandler(handler)
    return logger


logger = configurar_logger()


def classificar_erro(erro):
    """Retorna um título e uma mensagem amigável."""
    classificacoes = (
        (FileNotFoundError, 'Arquivo não encontrado', 'Um dos arquivos necessários não foi encontrado.\n\nVerifique os caminhos informados e tente novamente.'),
        (PermissionError, 'Erro de permissão', 'Não foi possível acessar um arquivo ou diretório.\n\nVerifique se o relatório está aberto no Excel e se você possui permissão para acessar os arquivos.'),
        (FileExistsError, 'Arquivo já existente', 'Já existe um arquivo no destino informado.\n\nEscolha outro nome ou autorize a substituição do arquivo.'),
        (IsADirectoryError, 'Caminho inválido', 'Foi informado um diretório onde era esperado um arquivo.'),
        (ValueError, 'Dados inválidos', 'Não foi possível validar os dados ou os parâmetros informados.\n\nVerifique os inventários e as informações selecionadas.'),
        (OSError, 'Erro de acesso ao arquivo', 'Ocorreu um problema durante o acesso a um arquivo ou diretório.\n\nVerifique os caminhos e tente novamente.'),
    )
    for tipo, titulo, mensagem in classificacoes:
        if isinstance(erro, tipo):
            return {'titulo': titulo, 'mensagem': mensagem}
    return {'titulo': 'Erro inesperado', 'mensagem': 'Ocorreu um erro inesperado durante a execução da aplicação.\n\nConsulte os detalhes técnicos para identificar o problema.'}


def registrar_erro(erro, contexto):
    """Registra a exceção e seu traceback original."""
    logger.error('%s | %s: %s', contexto, type(erro).__name__, str(erro),
                 exc_info=(type(erro), erro, erro.__traceback__))


def registrar_informacao(mensagem):
    logger.info(mensagem)


def registrar_aviso(mensagem):
    logger.warning(mensagem)


def tratar_erro(erro, contexto):
    """Registra e classifica uma exceção."""
    registrar_erro(erro, contexto)
    resultado = classificar_erro(erro)
    resultado['detalhes'] = f'{type(erro).__name__}: {erro}'
    return resultado
