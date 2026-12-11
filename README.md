# Validador de Inventários SNGPC

![Ícone da aplicação](assets/icon.png)

**Versão: 1.0.0 | Plataforma: Windows x64**

## Sobre o projeto

O Validador de Inventários SNGPC é uma aplicação desktop desenvolvida em Python para automatizar a comparação de inventários de medicamentos entre um sistema de gestão e o Sistema Nacional de Gerenciamento de Produtos Controlados (SNGPC).

O projeto surgiu da necessidade de otimizar a conferência de inventários durante a rotina de suporte técnico, reduzindo o tempo gasto em análises manuais e facilitando a identificação de divergências de estoque.

A aplicação realiza a extração dos dados do inventário SNGPC em PDF, importa o inventário do sistema de gestão em Excel, padroniza os registros, compara as quantidades dos medicamentos e gera um relatório detalhado de divergências.

Todo o processamento é realizado localmente, sem necessidade de conexão com a internet.

## Download da aplicação

A versão 1.0.0 foi preparada em dois formatos de distribuição para Windows de 64 bits.

Os arquivos serão disponibilizados na seção Releases deste repositório após a conclusão das verificações necessárias para publicação.

| Formato | Tamanho do download | Inicialização média |
|---|---:|---:|
| One Directory (recomendado) | 69,29 MB | 2,42 s |
| One File | 68,29 MB | 37,27 s |

Os tempos apresentados foram obtidos durante o benchmark realizado no ambiente de desenvolvimento e podem variar em outros computadores.

### One Directory — Recomendado

Formato recomendado para utilização diária, priorizando a velocidade e a previsibilidade da inicialização.

1. Baixe o arquivo `ValidadorSNGPC_v1.0.0_Windows_x64_OneDir.zip`.
2. Extraia todo o conteúdo do arquivo ZIP.
3. Abra a pasta `ValidadorSNGPC`.
4. Execute o arquivo `ValidadorSNGPC.exe`.

A pasta `_internal` contém as dependências necessárias para o funcionamento da aplicação e deve permanecer junto ao executável.

### One File

Formato alternativo destinado aos usuários que preferem utilizar um único arquivo executável.

1. Baixe o arquivo `ValidadorSNGPC_v1.0.0_Windows_x64_OneFile.exe`.
2. Salve o arquivo em uma pasta de sua preferência.
3. Execute a aplicação.

A versão One File pode apresentar uma demora maior na inicialização devido à extração temporária de suas dependências.

Aguarde a abertura da interface antes de tentar executar novamente.

### Requisitos para utilização

- Windows de 64 bits, arquitetura x64.
- Permissão de leitura dos inventários.
- Permissão de gravação na pasta de destino do relatório.
- Aplicativo compatível com arquivos XLSX para visualizar os relatórios.

As dependências Python estão incorporadas aos executáveis, que foram projetados para funcionar sem a instalação separada do Python.

A validação em computadores sem Python instalado permanece pendente.

O Microsoft Excel não é necessário para gerar os relatórios, apenas um aplicativo compatível para visualizá-los.

## Objetivos

- Automatizar a extração dos dados do inventário SNGPC em PDF.
- Realizar a leitura do inventário Excel do sistema de gestão.
- Padronizar e validar os registros dos medicamentos.
- Comparar as quantidades utilizando o Registro MS.
- Identificar divergências de estoque entre as fontes.
- Identificar produtos ausentes em cada inventário.
- Reduzir o tempo gasto na conferência manual de inventários.
- Gerar relatórios automatizados em Excel.
- Disponibilizar uma interface gráfica de fácil utilização.
- Facilitar a utilização da ferramenta por profissionais de suporte técnico.

## Funcionalidades

### Importação e tratamento dos dados

- Extração automatizada de inventários SNGPC em PDF.
- Identificação automática do cabeçalho do inventário Excel.
- Validação dos arquivos de entrada.
- Limpeza e padronização dos dados.
- Padronização dos registros MS.
- Agrupamento de medicamentos com registros repetidos.
- Validação das quantidades importadas.
- Validação da integridade dos agrupamentos.

### Comparação dos inventários

- Comparação automatizada das quantidades.
- Classificação das divergências de estoque.
- Identificação de medicamentos exclusivos de cada inventário.
- Identificação de registros MS associados a múltiplos códigos internos ou descrições.
- Preservação das descrições dos medicamentos das duas fontes.
- Cálculo da diferença líquida e absoluta de estoque.
- Validação da consistência dos resultados.

### Geração de relatórios

- Geração de relatórios Excel formatados.
- Organização dos resultados em três abas.
- Indicadores e gráfico de divergências.
- Filtros e formatação condicional.
- Preservação do Registro MS como texto.
- Validação dos dados exportados.
- Personalização do destino e nome do relatório.
- Proteção dos arquivos originais.
- Confirmação de sobrescrita de relatórios existentes.

### Interface e utilização

- Interface gráfica responsiva.
- Processamento em segundo plano.
- Barra de progresso.
- Indicadores de resultados.
- Abertura direta do relatório gerado.
- Abertura da pasta de destino.
- Realização de comparações consecutivas.
- Tratamento de erros e registro de logs.
- Execução alternativa pelo terminal.
- Funcionamento offline.

### Distribuição

- Empacotamento utilizando PyInstaller.
- Executável com ícone personalizado.
- Execução da interface sem janela de terminal.
- Distribuição nos formatos One Directory e One File.
- Armazenamento persistente dos logs.
- Verificação de integridade dos pacotes por SHA-256.

## Regras de negócio

- O Registro MS é utilizado como chave de comparação.
- Os registros são padronizados mediante a remoção da pontuação.
- Os registros MS padronizados devem possuir 13 dígitos.
- Os lotes não são considerados na comparação.
- A validade dos medicamentos não é considerada como critério de comparação.
- Produtos com o mesmo Registro MS têm suas quantidades somadas.
- Nenhuma das fontes é considerada como referência absoluta.
- Produtos ausentes em uma fonte com quantidade zero na outra não são considerados divergentes.
- A presença dos produtos em cada inventário é preservada.
- As descrições dos medicamentos das duas fontes são preservadas.
- Os registros submetidos à comparação devem possuir dados válidos.
- Os arquivos originais não devem ser alterados durante o processamento.

### Cálculo da diferença

A diferença de estoque é calculada da seguinte maneira:

**Diferença = Quantidade Sistema - Quantidade SNGPC**

- Resultado positivo: estoque maior no Sistema.
- Resultado negativo: estoque maior no SNGPC.
- Resultado igual a zero: sem divergência.

A diferença absoluta representa a magnitude da divergência, independentemente do sinal.

### Exemplo de comparação

| Registro MS | Quantidade Sistema | Quantidade SNGPC | Diferença | Classificação |
|---|---:|---:|---:|---|
| 1000000000001 | 10 | 8 | +2 | Estoque maior no Sistema |
| 1000000000002 | 5 | 7 | -2 | Estoque maior no SNGPC |
| 1000000000003 | 4 | 4 | 0 | Sem divergência |
| 1000000000004 | 3 | 0 | +3 | Somente no Sistema |
| 1000000000005 | 0 | 2 | -2 | Somente no SNGPC |

Os registros MS apresentados são identificadores fictícios para fins ilustrativos.

Nas duas últimas linhas, considera-se que o medicamento está ausente no inventário cuja quantidade foi representada como zero.

### Classificação dos medicamentos

Os medicamentos são classificados nas seguintes categorias:

| Classificação | Descrição |
|---|---|
| Sem divergência | Quantidades iguais entre os inventários |
| Estoque maior no Sistema | Medicamento presente nas duas fontes, com quantidade maior no Sistema |
| Estoque maior no SNGPC | Medicamento presente nas duas fontes, com quantidade maior no SNGPC |
| Somente no Sistema | Medicamento presente exclusivamente no Sistema, com quantidade positiva |
| Somente no SNGPC | Medicamento presente exclusivamente no SNGPC, com quantidade positiva |

Medicamentos exclusivos de uma fonte com quantidade zero são classificados como sem divergência.

A presença do medicamento em cada inventário é registrada separadamente da classificação da divergência.

## Arquivos de entrada

### Inventário SNGPC

O inventário SNGPC deve ser disponibilizado em formato PDF, utilizando o layout de relatório suportado pela aplicação.

Os principais campos extraídos são:

| Campo | Descrição |
|---|---|
| REGISTRO | Registro MS do medicamento |
| MEDICAMENTO | Nome do medicamento |
| APRESENTAÇÃO | Apresentação comercial |
| FORMA FARM | Forma farmacêutica |
| QTD | Quantidade em estoque |

O campo HIST, quando presente no layout, não é utilizado na comparação.

A extração é realizada por meio das tabelas presentes no documento PDF.

### Inventário Sistema

O inventário do sistema de gestão deve ser disponibilizado em formato XLSX.

A aplicação espera as seguintes colunas:

| Coluna | Descrição |
|---|---|
| Código | Código interno do medicamento |
| Produto | Descrição do medicamento |
| Lote | Identificação do lote |
| Validade | Data de validade |
| Quantidade | Quantidade em estoque |
| Unidade | Unidade de medida |
| Registro MS | Registro do medicamento |
| Tipo de Produto | Classificação do produto |

A aplicação identifica automaticamente o cabeçalho nas primeiras 20 linhas da primeira planilha, permitindo a leitura de relatórios que possuem informações adicionais antes da tabela de medicamentos.

## Fluxo de funcionamento

1. Seleção do inventário SNGPC em PDF.
2. Seleção do inventário do Sistema em Excel.
3. Definição do destino do relatório.
4. Extração e importação dos dados.
5. Limpeza e padronização.
6. Validação dos registros.
7. Agrupamento dos medicamentos por Registro MS.
8. Comparação das quantidades.
9. Classificação das divergências.
10. Geração e validação do relatório Excel.
11. Apresentação dos resultados.

### Fluxograma

```mermaid
flowchart TD
    A[Inventário SNGPC - PDF] --> C[Extração dos dados]
    B[Inventário Sistema - Excel] --> D[Importação dos dados]

    C --> E[Limpeza e padronização]
    D --> E

    E --> F[Validação dos registros]
    F --> G[Agrupamento por Registro MS]
    G --> H[Comparação dos inventários]
    H --> I[Classificação das divergências]
    I --> J[Geração do relatório Excel]
    J --> K[Validação do relatório]
    K --> L[Apresentação dos resultados]
```

## Interface gráfica

A interface gráfica foi desenvolvida utilizando CustomTkinter, com foco na simplicidade e facilidade de utilização.

A aplicação permite selecionar os inventários, definir o destino do relatório, acompanhar o processamento e visualizar os principais indicadores da comparação.

O processamento é realizado em segundo plano, evitando que a interface fique bloqueada durante a execução.

### Indicadores apresentados

- Total de medicamentos comparados.
- Medicamentos sem divergência.
- Medicamentos com divergência.
- Quantidade total do Sistema.
- Quantidade total do SNGPC.
- Diferença líquida de estoque.

Após a conclusão, é possível abrir diretamente o relatório Excel ou sua pasta de destino.

Também é possível realizar novas comparações sem reiniciar a aplicação.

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
- Gráfico de divergências, quando aplicável.

### Divergências

Apresenta somente os medicamentos com diferenças de estoque, ordenados pela magnitude da divergência.

Essa aba permite direcionar a conferência para os medicamentos que necessitam de análise.

### Comparação completa

Apresenta todos os medicamentos analisados, incluindo aqueles sem divergência e os produtos exclusivos de cada inventário.

Essa aba permite consultar a comparação integral dos inventários.

### Recursos do relatório

- Cabeçalhos formatados.
- Filtros automáticos.
- Congelamento dos cabeçalhos nas tabelas de medicamentos.
- Ajuste da largura das colunas.
- Formatação condicional das diferenças.
- Preservação do Registro MS como texto.
- Identificação de múltiplos códigos internos.
- Identificação de múltiplas descrições.
- Validação dos dados após a exportação.

## Tecnologias utilizadas

| Tecnologia | Finalidade |
|---|---|
| Python 3.14.7 | Linguagem de programação |
| Pandas | Manipulação e análise dos dados |
| PDFPlumber | Extração de dados do PDF |
| OpenPyXL | Leitura, geração e formatação de arquivos Excel |
| CustomTkinter | Desenvolvimento da interface gráfica |
| Tkinter | Componentes e diálogos da interface |
| Logging | Registro de eventos e erros |
| Threading | Processamento em segundo plano |
| Queue | Comunicação entre processamento e interface |
| Pathlib | Manipulação de caminhos e arquivos |
| PyInstaller | Empacotamento e distribuição da aplicação |
| Jupyter Notebook | Exploração e validação dos dados |
| Pytest | Dependência reservada para futuros testes automatizados |
| Git | Controle de versão |
| GitHub | Hospedagem do repositório e distribuição |
| Venv | Isolamento do ambiente de desenvolvimento |
| Visual Studio Code | Ambiente de desenvolvimento |
| SHA-256 | Verificação de integridade dos pacotes |

## Estrutura do projeto

```text
validador-inventarios-sngpc/
│
├── assets/
│   ├── icon.png
│   └── icon.ico
│
├── data/
│   ├── input/
│   ├── processed/
│   └── output/
│
├── notebooks/
│
├── src/
│   ├── pdf_reader.py
│   ├── excel_reader.py
│   ├── data_processor.py
│   ├── comparator.py
│   ├── report_generator.py
│   ├── controller.py
│   ├── error_handler.py
│   └── gui.py
│
├── .gitignore
├── app.py
├── main.py
├── README.md
├── LEIA-ME.txt
├── requirements.txt
├── ValidadorSNGPC.spec
└── ValidadorSNGPC_OneFile.spec
```

### Diretórios do projeto

| Diretório | Responsabilidade |
|---|---|
| `assets/` | Recursos visuais e ícones da aplicação |
| `data/input/` | Inventários utilizados durante o desenvolvimento |
| `data/processed/` | Dados intermediários |
| `data/output/` | Relatórios gerados durante o desenvolvimento |
| `notebooks/` | Exploração, experimentação e validação dos dados |
| `src/` | Módulos responsáveis pelas funcionalidades da aplicação |

### Diretórios locais

Os diretórios abaixo são utilizados durante o desenvolvimento, execução ou empacotamento e não são versionados no Git.

| Diretório | Responsabilidade |
|---|---|
| `.venv/` | Ambiente virtual Python |
| `logs/` | Registros de execução em desenvolvimento |
| `build/` | Arquivos intermediários do PyInstaller |
| `dist/` | Executáveis gerados pelo PyInstaller |
| `release/` | Pacotes finais preparados para publicação |
| `__pycache__/` | Arquivos de cache do Python |

Os inventários reais, dados processados e relatórios gerados também não devem ser versionados.

## Arquitetura da aplicação

| Módulo | Responsabilidade |
|---|---|
| `pdf_reader.py` | Extração e tratamento do inventário SNGPC |
| `excel_reader.py` | Importação e tratamento do inventário Sistema |
| `data_processor.py` | Padronização, validação e agrupamento |
| `comparator.py` | Comparação e classificação das divergências |
| `report_generator.py` | Geração, formatação e validação do relatório |
| `controller.py` | Orquestração das etapas de processamento |
| `error_handler.py` | Tratamento de erros e gerenciamento de logs |
| `gui.py` | Interface gráfica |
| `app.py` | Inicialização da aplicação gráfica |
| `main.py` | Execução pelo terminal |

A separação das responsabilidades permite realizar manutenções e implementar novas funcionalidades sem concentrar toda a lógica em um único arquivo.

### Arquitetura simplificada

```mermaid
flowchart TD
    A[app.py] --> B[gui.py]
    B --> C[controller.py]

    C --> D[pdf_reader.py]
    C --> E[excel_reader.py]
    C --> F[data_processor.py]
    C --> G[comparator.py]
    C --> H[report_generator.py]

    B --> I[error_handler.py]

    J[main.py] --> D
    J --> E
    J --> F
    J --> G
    J --> H

    H --> K[Relatório Excel]
    I --> L[Arquivo de log]
```

## Instalação para desenvolvimento

Esta seção é destinada aos desenvolvedores que desejam executar ou modificar o código-fonte da aplicação.

Os usuários que desejam apenas utilizar o programa podem obter os executáveis na seção Releases, após sua publicação.

### Pré-requisitos

- Windows.
- Python 3.14.7, versão utilizada no desenvolvimento.
- Git, caso a obtenção do projeto seja realizada por clonagem.
- Editor de código de sua preferência.

### Configuração do ambiente

Após baixar ou clonar o repositório, abra a pasta do projeto no terminal.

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

Verifique a integridade das dependências:

```powershell
python -m pip check
```

Resultado esperado:

```text
No broken requirements found.
```

### Dependências do projeto

| Dependência | Versão |
|---|---|
| pandas | 3.1.1 |
| pdfplumber | 0.11.11 |
| openpyxl | 3.1.5 |
| customtkinter | 6.0.0 |
| ipykernel | 7.4.0 |
| pytest | 9.2.0 |
| pyinstaller | 6.22.3 |

As versões das dependências diretas estão definidas no arquivo `requirements.txt`.

## Como utilizar

### Interface gráfica

Para executar a aplicação pelo código-fonte, utilize:

```powershell
python app.py
```

Para utilizar a versão empacotada, execute o arquivo `.exe` correspondente ao formato escolhido.

Na aplicação:

1. Selecione o inventário SNGPC em PDF.
2. Selecione o inventário Sistema em Excel.
3. Defina o local e o nome do relatório.
4. Clique em **Comparar inventários**.
5. Aguarde a conclusão do processamento.
6. Consulte os indicadores apresentados.
7. Clique em **Abrir relatório** para visualizar os resultados.
8. Utilize **Abrir pasta** para acessar o diretório de destino.

Caso o relatório já exista, a aplicação solicitará confirmação antes de realizar a sobrescrita.

### Interface de linha de comando

A aplicação também pode ser executada pelo terminal:

```powershell
python main.py
```

Durante a execução, serão solicitados:

- Caminho do inventário SNGPC em PDF.
- Caminho do inventário Sistema em Excel.
- Diretório de destino do relatório.
- Nome do arquivo de saída.

O processamento será realizado automaticamente e os resultados serão apresentados no terminal.

O relatório Excel será salvo no destino informado.

## Tratamento de erros

A aplicação possui tratamento de erros para situações que podem ocorrer durante a utilização.

Entre os principais cenários tratados estão:

- Arquivos inexistentes.
- Formatos de arquivos incompatíveis.
- Inventários sem registros válidos.
- Ausência de colunas obrigatórias.
- Registros MS inválidos nos dados submetidos à validação.
- Quantidades inválidas.
- Falhas durante a comparação.
- Falhas durante a geração do relatório.
- Arquivos de saída bloqueados.
- Problemas de permissão.
- Tentativas de sobrescrever arquivos existentes.
- Tentativas de utilizar um arquivo de origem como destino do relatório.

Na interface gráfica, os erros são apresentados por meio de mensagens visuais.

Os detalhes técnicos das falhas são registrados nos arquivos de log, facilitando a investigação e manutenção da aplicação.

## Logs da aplicação

O gerenciamento de logs é realizado utilizando o módulo Logging do Python.

São registrados eventos relacionados à inicialização, processamento dos inventários, geração dos relatórios, avisos e falhas.

### Ambiente de desenvolvimento

Os logs são armazenados na pasta:

```text
logs/
└── validador_sngpc.log
```

### Aplicação empacotada

Os logs são armazenados no diretório local do usuário:

```text
%LOCALAPPDATA%\ValidadorSNGPC\logs\
```

Exemplo de estrutura:

```text
ValidadorSNGPC/
└── logs/
    └── validador_sngpc.log
```

O armazenamento dos logs fora da pasta do executável permite preservar os registros após o encerramento ou atualização da aplicação.

A aplicação utiliza rotação de logs, com limite de aproximadamente 5 MB por arquivo e até três arquivos de backup.

## Empacotamento da aplicação

O projeto utiliza o PyInstaller para gerar executáveis independentes para Windows.

São disponibilizados dois arquivos de configuração:

| Arquivo | Formato |
|---|---|
| `ValidadorSNGPC.spec` | One Directory |
| `ValidadorSNGPC_OneFile.spec` | One File |

Os arquivos de configuração centralizam as definições de empacotamento, incluindo recursos, dependências, ícones e comportamento do executável.

### One Directory

Com o ambiente virtual ativo, execute:

```powershell
python -m PyInstaller --clean --noconfirm ValidadorSNGPC.spec
```

Estrutura gerada:

```text
dist/
└── ValidadorSNGPC/
    ├── ValidadorSNGPC.exe
    └── _internal/
```

Nesse formato, as dependências são armazenadas junto ao executável.

A pasta completa deve ser preservada durante a distribuição.

### One File

Com o ambiente virtual ativo, execute:

```powershell
python -m PyInstaller --clean --noconfirm ValidadorSNGPC_OneFile.spec
```

Estrutura gerada:

```text
dist/
└── ValidadorSNGPC.exe
```

Nesse formato, as dependências e os recursos são incorporados ao executável.

Durante a inicialização, o PyInstaller realiza a extração temporária dos recursos necessários para a execução da aplicação.

Os arquivos temporários são normalmente removidos após o encerramento.

Os relatórios e logs são armazenados fora desse diretório temporário.

### Configurações de distribuição

Ambos os formatos possuem:

- Dependências incorporadas.
- Recursos do CustomTkinter.
- Ícone personalizado.
- Interface sem janela de terminal.
- Tratamento de erros.
- Armazenamento persistente dos logs.
- Processamento local e offline.

## Benchmark dos formatos de distribuição

Foram avaliados os formatos One Directory e One File do PyInstaller, considerando tamanho, tempo de inicialização e tempo de processamento.

O objetivo foi identificar o formato mais adequado para a utilização diária da aplicação.

### Metodologia

- Cinco medições de inicialização para cada formato.
- Três medições de processamento para cada formato.
- Utilização dos mesmos inventários.
- Execução no mesmo computador.
- Medição manual dos tempos.
- Comparação do tamanho das distribuições.
- Comparação do tamanho dos pacotes finais de download.

### Tempo de inicialização

| Teste | One Directory | One File |
|---|---:|---:|
| 1 | 2,89 s | 21,75 s |
| 2 | 2,58 s | 46,70 s |
| 3 | 2,23 s | 49,19 s |
| 4 | 2,22 s | 21,80 s |
| 5 | 2,17 s | 46,93 s |
| **Média** | **2,42 s** | **37,27 s** |
| **Mediana** | **2,23 s** | **46,70 s** |

O One Directory apresentou uma inicialização significativamente mais rápida e previsível no ambiente avaliado.

### Tempo de processamento

| Teste | One Directory | One File |
|---|---:|---:|
| 1 | 14,80 s | 12,62 s |
| 2 | 11,90 s | 11,90 s |
| 3 | 11,80 s | 11,90 s |
| **Média** | **12,83 s** | **12,14 s** |
| **Mediana** | **11,90 s** | **11,90 s** |

Os dois formatos apresentaram tempos semelhantes durante o processamento dos inventários.

A quantidade de medições realizadas não permite concluir que um dos formatos seja efetivamente mais rápido nessa etapa.

### Tamanho da distribuição

| Indicador | One Directory | One File |
|---|---:|---:|
| Tamanho da distribuição | 138,93 MB | 68,29 MB |
| Tamanho do download | 69,29 MB | 68,29 MB |

O formato One File apresentou uma redução de aproximadamente 50,85% no tamanho da distribuição não compactada.

Entretanto, após a compactação do One Directory em ZIP, a diferença entre os tamanhos de download foi de apenas 1 MB.

Os tamanhos foram calculados utilizando a unidade `1MB` do PowerShell, equivalente a 1.048.576 bytes.

### Resumo dos resultados

| Critério | One Directory | One File |
|---|---|---|
| Inicialização | Mais rápida | Mais lenta |
| Previsibilidade da inicialização | Maior | Menor |
| Processamento dos inventários | Semelhante | Semelhante |
| Facilidade de distribuição | Arquivo ZIP | Executável único |
| Facilidade de atualização | Substituição da pasta | Substituição do executável |
| Tamanho do download | 69,29 MB | 68,29 MB |
| Funcionamento offline | Validado | Validado |
| Persistência dos logs | Validada | Validada |
| Execução em outro computador | Pendente | Pendente |

### Conclusão do benchmark

O One Directory apresentou um tempo médio de inicialização aproximadamente 15,4 vezes menor que o One File no ambiente avaliado.

Considerando a diferença de apenas 1 MB no tamanho do download e os tempos semelhantes de processamento, o One Directory foi definido como formato recomendado para utilização diária.

O One File também será disponibilizado como alternativa para usuários que priorizam a praticidade de um executável único.

### Limitações do benchmark

Os testes foram realizados em um único computador, com uma quantidade limitada de medições manuais.

Os resultados podem variar conforme:

- Hardware.
- Sistema operacional.
- Desempenho do armazenamento.
- Antivírus.
- Cache.
- Processos em segundo plano.
- Condições de execução.

A causa exata da variação no tempo de inicialização do One File não foi investigada individualmente.

A validação em outros computadores permanece pendente.

## Pacotes de distribuição

Os arquivos preparados para a versão 1.0.0 são organizados localmente da seguinte maneira:

```text
release/
└── v1.0.0/
    ├── ValidadorSNGPC_v1.0.0_Windows_x64_OneDir.zip
    ├── ValidadorSNGPC_v1.0.0_Windows_x64_OneFile.exe
    ├── LEIA-ME.txt
    └── SHA256SUMS.txt
```

| Arquivo | Finalidade |
|---|---|
| `ValidadorSNGPC_v1.0.0_Windows_x64_OneDir.zip` | Distribuição recomendada |
| `ValidadorSNGPC_v1.0.0_Windows_x64_OneFile.exe` | Distribuição alternativa |
| `LEIA-ME.txt` | Instruções de utilização |
| `SHA256SUMS.txt` | Hashes de integridade dos pacotes |

Os pacotes finais não são armazenados diretamente no histórico do Git.

A distribuição será realizada por meio do GitHub Releases.

A estrutura dos pacotes poderá receber arquivos adicionais de licença e avisos legais antes da publicação.

## Verificação de integridade

Os pacotes de distribuição possuem hashes SHA-256, permitindo verificar se os arquivos baixados correspondem aos arquivos originalmente publicados.

Os hashes são disponibilizados no arquivo `SHA256SUMS.txt`.

Para verificar o pacote One Directory, execute no PowerShell:

```powershell
Get-FileHash `
    ".\ValidadorSNGPC_v1.0.0_Windows_x64_OneDir.zip" `
    -Algorithm SHA256
```

Para verificar o pacote One File:

```powershell
Get-FileHash `
    ".\ValidadorSNGPC_v1.0.0_Windows_x64_OneFile.exe" `
    -Algorithm SHA256
```

Compare o resultado apresentado com o hash correspondente no arquivo `SHA256SUMS.txt`.

Os valores devem ser iguais, independentemente do uso de letras maiúsculas ou minúsculas.

A verificação SHA-256 permite identificar alterações nos arquivos, mas não substitui uma assinatura digital nem comprova, isoladamente, a autenticidade do desenvolvedor.

## Validação da aplicação

Durante o desenvolvimento, foram realizadas validações manuais para verificar a consistência dos dados e o funcionamento das funcionalidades implementadas.

### Validação dos dados

- Extração dos registros do inventário SNGPC.
- Importação dos registros do inventário Sistema.
- Padronização dos registros MS.
- Identificação de registros repetidos.
- Preservação das quantidades durante o agrupamento.
- Comparação das quantidades entre as fontes.
- Classificação das divergências.
- Preservação da presença dos medicamentos.
- Consistência dos indicadores.
- Validação dos dados exportados.

### Validação da interface gráfica

- Seleção dos arquivos.
- Definição do destino do relatório.
- Processamento em segundo plano.
- Atualização da barra de progresso.
- Apresentação dos indicadores.
- Geração e abertura dos relatórios.
- Confirmação de sobrescrita.
- Tratamento de erros.
- Realização de comparações consecutivas.
- Preservação dos arquivos originais.
- Registro dos logs.

### Validação dos executáveis

- Inicialização dos formatos One Directory e One File.
- Carregamento dos recursos gráficos.
- Apresentação dos ícones.
- Execução sem janela de terminal.
- Comparação dos inventários.
- Equivalência dos resultados.
- Geração dos relatórios.
- Funcionamento offline.
- Persistência dos logs.
- Execução fora da pasta original do projeto.
- Remoção dos recursos temporários do One File após encerramento normal.
- Validação dos pacotes finais de distribuição.

### Situação das validações

| Validação | Situação |
|---|---|
| Extração e importação dos inventários | Concluída |
| Padronização e agrupamento | Concluída |
| Comparação dos inventários | Concluída |
| Geração dos relatórios | Concluída |
| Interface gráfica | Concluída |
| Tratamento de erros | Concluída |
| Executável One Directory | Concluída |
| Executável One File | Concluída |
| Benchmark de desempenho | Concluída |
| Pacotes finais de distribuição | Concluída |
| Execução em outro computador sem Python | Pendente |
| Testes automatizados | Pendente |
| Auditoria complementar da extração do PDF | Pendente |

As validações concluídas correspondem aos cenários testados manualmente no ambiente de desenvolvimento e não representam garantia de compatibilidade com todos os ambientes ou arquivos possíveis.

## Segurança e privacidade

A aplicação foi desenvolvida para realizar o processamento dos inventários localmente.

Não é necessária conexão com a internet para comparar os arquivos ou gerar os relatórios.

Entre os cuidados adotados estão:

- Preservação dos inventários originais.
- Confirmação antes da sobrescrita de relatórios.
- Validação dos arquivos de entrada.
- Validação dos relatórios exportados.
- Armazenamento local dos logs.
- Exclusão de inventários reais do controle de versão.
- Exclusão de relatórios de clientes do controle de versão.
- Verificação de integridade dos pacotes de distribuição.

Os logs podem conter caminhos de arquivos e informações técnicas relacionadas aos erros.

Antes de compartilhar logs, inventários ou relatórios para fins de suporte, verifique se existem informações confidenciais.

Os executáveis da versão 1.0.0 não possuem assinatura digital.

O Windows SmartScreen ou ferramentas de segurança poderão apresentar avisos durante a execução.

Não desative as proteções do computador. Em caso de bloqueio, consulte o responsável pela segurança do ambiente.

## Atualizações da aplicação

Para atualizar a aplicação, obtenha uma nova versão na seção Releases do repositório.

### Atualização do One Directory

1. Feche a aplicação.
2. Baixe o novo arquivo ZIP.
3. Extraia o conteúdo em uma nova pasta.
4. Execute a nova versão.
5. Após confirmar o funcionamento, remova a versão anterior, se desejar.

### Atualização do One File

1. Feche a aplicação.
2. Baixe o novo executável.
3. Salve o arquivo em uma pasta de sua preferência.
4. Execute a nova versão.

Recomenda-se armazenar os inventários e relatórios em diretórios separados da aplicação.

Os logs armazenados no LOCALAPPDATA não são removidos automaticamente durante a substituição do executável.

## Versionamento

O projeto adota o padrão de versionamento semântico, utilizando a estrutura:

```text
MAJOR.MINOR.PATCH
```

| Componente | Finalidade |
|---|---|
| MAJOR | Alterações incompatíveis |
| MINOR | Novas funcionalidades compatíveis |
| PATCH | Correções de erros compatíveis |

Exemplos:

| Versão | Descrição |
|---|---|
| v1.0.0 | Primeira versão |
| v1.0.1 | Correções de erros |
| v1.1.0 | Inclusão de novas funcionalidades |
| v2.0.0 | Alterações incompatíveis |

### Versão 1.0.0

Primeira versão preparada para distribuição, contemplando:

- Extração do inventário SNGPC em PDF.
- Importação do inventário Sistema em Excel.
- Padronização e agrupamento dos medicamentos.
- Comparação e classificação das divergências.
- Geração de relatórios Excel.
- Interface gráfica desktop.
- Interface de linha de comando.
- Processamento em segundo plano.
- Tratamento de erros.
- Registro persistente de logs.
- Distribuição One Directory.
- Distribuição One File.
- Instruções de utilização.
- Verificação de integridade por SHA-256.

## Limitações conhecidas

- A aplicação foi desenvolvida para layouts específicos de inventários PDF e Excel.
- A extração do PDF depende da estrutura das tabelas presentes no documento.
- A aplicação não possui suporte genérico a documentos digitalizados que necessitam de OCR.
- A comparação é realizada exclusivamente pelo Registro MS.
- Não é realizada comparação individual por lote ou validade.
- A validação do Registro MS verifica sua estrutura, não sua autenticidade perante a Anvisa.
- As quantidades dos inventários devem representar unidades equivalentes.
- A aplicação não realiza conversão automática entre unidades de estoque.
- Produtos exclusivos de um inventário com quantidade zero não são classificados como divergentes.
- Nenhum dos inventários é considerado automaticamente correto.
- A auditoria complementar das linhas descartadas durante a extração do PDF permanece pendente.
- Os testes automatizados ainda não foram implementados.
- A execução em computadores sem Python instalado ainda não foi validada.
- A compatibilidade com outros sistemas operacionais e arquiteturas não foi validada.
- Os executáveis não possuem assinatura digital.
- O tempo de inicialização do formato One File pode variar significativamente entre ambientes.

A ferramenta possui caráter auxiliar e não substitui a conferência dos inventários pelo profissional responsável.

A aplicação não realiza alterações nos estoques do sistema de gestão ou do SNGPC e não transmite movimentações à Anvisa.

## Roadmap

### Fase 1 — Definição dos requisitos

- [x] Definição do problema.
- [x] Identificação das fontes de dados.
- [x] Definição das regras de negócio.

### Fase 2 — Documentação inicial

- [x] Definição dos objetivos.
- [x] Criação do README.

### Fase 3 — Configuração do ambiente

- [x] Criação da estrutura do projeto.
- [x] Configuração do ambiente virtual.
- [x] Instalação das dependências.

### Fase 4 — Controle de versão

- [x] Configuração do Git.
- [x] Criação do repositório GitHub.
- [x] Configuração do `.gitignore`.

### Fase 5 — Extração do inventário SNGPC

- [x] Exploração da estrutura do PDF.
- [x] Extração das tabelas.
- [x] Tratamento dos registros.
- [x] Implementação do módulo de leitura do PDF.

### Fase 6 — Importação do inventário Sistema

- [x] Exploração da estrutura do Excel.
- [x] Validação das colunas.
- [x] Identificação automática do cabeçalho.
- [x] Implementação do módulo de leitura do Excel.

### Fase 7 — Padronização e validação

- [x] Normalização dos registros MS.
- [x] Padronização das colunas.
- [x] Agrupamento dos medicamentos.
- [x] Validação das quantidades.

### Fase 8 — Comparação dos inventários

- [x] Relacionamento dos inventários.
- [x] Identificação da presença dos medicamentos.
- [x] Cálculo das diferenças.
- [x] Classificação das divergências.
- [x] Geração dos indicadores.

### Fase 9 — Geração dos relatórios

- [x] Criação da aba Resumo.
- [x] Criação da aba Divergências.
- [x] Criação da aba Comparação completa.
- [x] Formatação do relatório.
- [x] Validação dos dados exportados.

### Fase 10 — Interface gráfica

- [x] Desenvolvimento da interface desktop.
- [x] Seleção dos inventários.
- [x] Definição do destino do relatório.
- [x] Integração dos módulos.
- [x] Processamento em segundo plano.
- [x] Barra de progresso.
- [x] Indicadores de resultados.
- [x] Tratamento visual de erros.
- [x] Registro de logs.
- [x] Ícone personalizado.
- [x] Validação manual da interface.

### Fase 12 — Distribuição

- [x] Instalação e configuração do PyInstaller.
- [x] Geração do primeiro executável.
- [x] Configuração dos recursos e dependências.
- [x] Configuração dos arquivos `.spec`.
- [x] Geração do executável sem terminal.
- [x] Geração do executável One File.
- [x] Validação do executável One File.
- [x] Benchmark dos formatos de distribuição.
- [x] Definição dos formatos oficiais.
- [x] Preparação dos pacotes finais.
- [x] Geração dos hashes SHA-256.
- [x] Revisão das licenças das dependências.
- [x] Finalização da documentação e versionamento.
- [x] Publicação da versão 1.0.0 no GitHub Releases.

## Licença

Este projeto está licenciado sob a [Licença MIT](LICENSE).

As bibliotecas e os componentes de terceiros utilizados pela aplicação permanecem sujeitos às suas respectivas licenças.

Os avisos e textos de licença coletados estão disponíveis no arquivo `THIRD_PARTY_NOTICES.txt` e no diretório `licenses/`.

Copyright (c) 2026 Victor Nascimento.