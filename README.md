# Validador de Inventários SNGPC

![Ícone da aplicação](assets/icon.png)

## Sobre o projeto

O Validador de Inventários SNGPC é uma aplicação desenvolvida em Python para automatizar a comparação de inventários de medicamentos entre um sistema de gestão e o Sistema Nacional de Gerenciamento de Produtos Controlados (SNGPC).

O projeto surgiu da necessidade de otimizar a conferência de inventários durante a rotina de suporte técnico, reduzindo o tempo gasto em análises manuais e facilitando a identificação de divergências de estoque.

## Objetivos

- Automatizar a extração dos dados do inventário SNGPC em PDF.
- Realizar a leitura do inventário Excel do sistema de gestão.
- Padronizar e validar os registros dos medicamentos.
- Comparar as quantidades utilizando o Registro MS.
- Identificar divergências de estoque entre as fontes.
- Identificar produtos ausentes em cada inventário.
- Gerar relatórios automatizados em Excel.
- Disponibilizar uma interface gráfica de fácil utilização.

## Funcionalidades

- Extração automatizada de inventários SNGPC em PDF.
- Identificação automática do cabeçalho do inventário Excel.
- Padronização dos registros MS.
- Agrupamento de medicamentos com registros repetidos.
- Comparação automatizada das quantidades.
- Classificação das divergências de estoque.
- Identificação de registros MS associados a múltiplos códigos internos ou descrições.
- Geração de relatórios Excel formatados.
- Validação dos dados exportados.
- Interface gráfica responsiva.
- Processamento em segundo plano.
- Barra de progresso e indicadores de resultados.
- Personalização do destino do relatório.
- Proteção dos arquivos originais.
- Confirmação de sobrescrita de relatórios existentes.
- Tratamento de erros e registro de logs.
- Execução alternativa pelo terminal.

## Regras de negócio

- O Registro MS é utilizado como chave de comparação.
- Os registros são padronizados mediante a remoção da pontuação.
- Os registros MS padronizados devem possuir 13 dígitos.
- Os lotes não são considerados na comparação.
- Produtos com o mesmo Registro MS têm suas quantidades somadas.
- Nenhuma das fontes é considerada como referência absoluta.
- Produtos ausentes com quantidade zero na outra fonte não são considerados divergentes.
- A presença dos produtos em cada inventário é preservada.
- As descrições dos medicamentos das duas fontes são preservadas.
- Registros inválidos devem ser identificados e sinalizados.

### Cálculo da diferença

A diferença de estoque é calculada da seguinte maneira:

**Diferença = Quantidade Sistema - Quantidade SNGPC**

- Resultado positivo: estoque maior no Sistema.
- Resultado negativo: estoque maior no SNGPC.
- Resultado igual a zero: sem divergência.

A diferença absoluta representa a magnitude da divergência, independentemente do sinal.

### Classificação dos medicamentos

Os medicamentos são classificados nas seguintes categorias:

- Sem divergência.
- Estoque maior no Sistema.
- Estoque maior no SNGPC.
- Somente no Sistema.
- Somente no SNGPC.

Medicamentos exclusivos de uma fonte com quantidade zero são classificados como sem divergência.

## Fluxo de funcionamento

1. Seleção do inventário SNGPC em PDF.
2. Seleção do inventário do Sistema em Excel.
3. Extração e importação dos dados.
4. Limpeza e padronização.
5. Validação dos registros.
6. Agrupamento dos medicamentos por Registro MS.
7. Comparação das quantidades.
8. Classificação das divergências.
9. Geração e validação do relatório Excel.
10. Apresentação dos resultados.

## Interface gráfica

A interface gráfica foi desenvolvida utilizando CustomTkinter, com foco na simplicidade e facilidade de utilização.

A aplicação permite selecionar os inventários, definir o destino do relatório, acompanhar o processamento e visualizar os principais indicadores da comparação.

### Indicadores apresentados

- Total de medicamentos comparados.
- Medicamentos sem divergência.
- Medicamentos com divergência.
- Quantidade total do Sistema.
- Quantidade total do SNGPC.
- Diferença líquida de estoque.

Após a conclusão, é possível abrir diretamente o relatório Excel ou sua pasta de destino.

## Relatório de comparação

O relatório é disponibilizado em formato Excel, organizado em três abas.

### Resumo

Apresenta os indicadores gerais da comparação, incluindo:

- Total de medicamentos comparados.
- Quantidade de medicamentos divergentes.
- Quantidade de medicamentos sem divergência.
- Percentuais de concordância e divergência.
- Quantidades totais dos inventários.
- Diferença líquida e absoluta.
- Classificação dos medicamentos.
- Alertas cadastrais.
- Gráfico de divergências.

### Divergências

Apresenta somente os medicamentos com diferenças de estoque, ordenados pela magnitude da divergência.

### Comparação completa

Apresenta todos os medicamentos analisados, incluindo aqueles sem divergência e os produtos exclusivos de cada inventário.

Os relatórios possuem filtros, formatação condicional, cabeçalhos formatados e preservação do Registro MS como texto.

## Tecnologias utilizadas

| Tecnologia | Finalidade |
|---|---|
| Python 3.14.7 | Linguagem de programação |
| Pandas | Manipulação e análise dos dados |
| PDFPlumber | Extração de dados do PDF |
| OpenPyXL | Geração e formatação de relatórios Excel |
| CustomTkinter | Interface gráfica |
| Jupyter Notebook | Exploração e validação dos dados |
| Pytest | Estrutura de testes automatizados |
| Git | Controle de versão |
| GitHub | Hospedagem do repositório |
| Venv | Isolamento do ambiente de desenvolvimento |

## Estrutura do projeto

```
validador-inventarios-sngpc/
├── assets/
│   ├── icon.png
│   └── icon.ico
├── data/
│   ├── input/
│   ├── processed/
│   └── output/
├── notebooks/
│   ├── 01_extracao_pdf.ipynb
│   ├── 02_leitura_excel.ipynb
│   ├── 03_padronizacao_inventarios.ipynb
│   ├── 04_comparacao_inventarios.ipynb
│   └── 05_geracao_relatorio.ipynb
├── src/
│   ├── pdf_reader.py
│   ├── excel_reader.py
│   ├── data_processor.py
│   ├── comparator.py
│   ├── report_generator.py
│   ├── controller.py
│   ├── error_handler.py
│   └── gui.py
├── tests/
├── .gitignore
├── app.py
├── main.py
├── pytest.ini
├── README.md
└── requirements.txt
```

## Arquitetura da aplicação

| Módulo | Responsabilidade |
|---|---|
| pdf_reader.py | Extração e tratamento do inventário SNGPC |
| excel_reader.py | Importação e tratamento do inventário Sistema |
| data_processor.py | Padronização, validação e agrupamento |
| comparator.py | Comparação e classificação das divergências |
| report_generator.py | Geração, formatação e validação do relatório |
| controller.py | Orquestração das etapas de processamento |
| error_handler.py | Tratamento de erros e gerenciamento de logs |
| gui.py | Interface gráfica |
| app.py | Inicialização da aplicação gráfica |
| main.py | Execução pelo terminal |

A separação das responsabilidades permite realizar manutenções e implementar novas funcionalidades sem concentrar toda a lógica em um único arquivo.

## Instalação

### Pré-requisitos

- Windows.
- Python 3.14.7, versão utilizada no desenvolvimento.
- Git, caso a obtenção do projeto seja realizada por clonagem.

### Configuração do ambiente

Após baixar o repositório, abra a pasta do projeto no terminal.

Crie o ambiente virtual:

```powershell
python -m venv .venv
```

Ative o ambiente virtual:

```powershell
.\.venv\Scripts\Activate.ps1
```

Instale as dependências:

```powershell
python -m pip install -r requirements.txt
```

## Como utilizar

### Interface gráfica

Execute:

```powershell
python app.py
```

Na aplicação:

1. Selecione o inventário SNGPC em PDF.
2. Selecione o inventário Sistema em