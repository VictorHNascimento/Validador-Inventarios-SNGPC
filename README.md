# Validador de Inventários SNGPC

## Sobre o projeto

O Validador de Inventários SNGPC é um software desenvolvido
em Python para automatizar a comparação de inventários de
medicamentos entre um sistema de gestão e o Sistema Nacional
de Gerenciamento de Produtos Controlados (SNGPC).

O projeto busca reduzir o tempo gasto na conferência manual
dos inventários, identificar divergências de estoque e
facilitar a análise dos resultados.

## Objetivos

- Automatizar a extração dos dados do inventário SNGPC em PDF.
- Realizar a leitura do inventário Excel do sistema.
- Padronizar e validar os registros dos medicamentos.
- Comparar as quantidades utilizando o Registro MS.
- Identificar divergências de estoque entre as fontes.
- Identificar produtos ausentes em cada inventário.
- Gerar relatórios automatizados em Excel.
- Disponibilizar uma interface gráfica de fácil utilização.

## Regras de negócio

- O Registro MS será utilizado como chave de comparação.
- Os registros serão padronizados, removendo a pontuação.
- Os lotes não serão considerados na comparação.
- Produtos com o mesmo Registro MS terão suas quantidades somadas.
- Nenhuma das fontes será considerada como referência absoluta.
- Produtos ausentes com quantidade zero na outra fonte não
  serão considerados divergentes.
- As descrições dos medicamentos das duas fontes serão preservadas.
- Registros inválidos deverão ser identificados e sinalizados.

## Fluxo de funcionamento

1. Importação do inventário SNGPC em PDF.
2. Importação do inventário do sistema em Excel.
3. Extração dos dados.
4. Limpeza e padronização.
5. Validação dos registros.
6. Agrupamento dos produtos.
7. Comparação das quantidades.
8. Classificação das divergências.
9. Geração do relatório final.

## Tecnologias previstas

- Python
- Pandas
- PDFPlumber
- OpenPyXL
- Pytest
- Git
- GitHub
- Venv

## Relatório de comparação

O relatório será disponibilizado em formato Excel,
organizado em três abas:

- Resumo: indicadores gerais da comparação.
- Divergências: produtos com diferenças de estoque.
- Comparação completa: todos os produtos analisados.

## Status do projeto

Em desenvolvimento.

## Segurança dos dados

Os arquivos reais utilizados nas comparações não serão
disponibilizados no repositório.

Os testes públicos deverão utilizar dados fictícios ou
devidamente anonimizados.

## Documentação

A documentação técnica, os requisitos, as regras de negócio
e o planejamento do desenvolvimento serão disponibilizados
na pasta `docs/`.
