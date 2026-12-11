# -*- mode: python ; coding: utf-8 -*-

from pathlib import Path
from PyInstaller.utils.hooks import collect_all


# ==========================================
# Configurações da aplicação
# ==========================================

NOME_APLICACAO = "ValidadorSNGPC"

PASTA_PROJETO = Path(SPECPATH).resolve()

ARQUIVO_PRINCIPAL = PASTA_PROJETO / "app.py"
PASTA_ASSETS = PASTA_PROJETO / "assets"
CAMINHO_ICONE = PASTA_ASSETS / "icon.ico"

EXIBIR_CONSOLE = False
UTILIZAR_UPX = False


# ==========================================
# Recursos e dependências
# ==========================================

datas = [
    (str(PASTA_ASSETS), "assets")
]

binaries = []
hiddenimports = []


# Recursos do CustomTkinter
ctk_datas, ctk_binaries, ctk_hiddenimports = collect_all(
    "customtkinter"
)

datas += ctk_datas
binaries += ctk_binaries
hiddenimports += ctk_hiddenimports


# ==========================================
# Análise das dependências
# ==========================================

a = Analysis(
    [str(ARQUIVO_PRINCIPAL)],
    pathex=[str(PASTA_PROJETO)],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)


# ==========================================
# Empacotamento dos módulos Python
# ==========================================

pyz = PYZ(a.pure)


# ==========================================
# Configuração do executável
# ==========================================

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name=NOME_APLICACAO,
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=UTILIZAR_UPX,
    console=EXIBIR_CONSOLE,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=[str(CAMINHO_ICONE)],
)


# ==========================================
# Distribuição One Directory
# ==========================================

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=UTILIZAR_UPX,
    upx_exclude=[],
    name=NOME_APLICACAO,
)