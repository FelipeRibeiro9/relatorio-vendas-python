# Relatório de Vendas em Python

![CI](https://github.com/FelipeRibeiro9/relatorio-vendas-python/actions/workflows/ci.yml/badge.svg)

Automação em **Python** que lê planilhas CSV de vendas, limpa os dados, calcula os indicadores do período e gera um relatório em **Excel** (7 abas formatadas) e em **HTML** (com gráficos). Substitui o trabalho manual de juntar planilhas mensais e montar o fechamento de vendas, uma tarefa comum em empresas que usam ERP.

![Relatório HTML](docs/relatorio.png)

## O que faz

1. **Lê** todos os CSV de uma pasta, detectando o separador (`;` ou `,`) e aceitando números em formato brasileiro (`1.250,50`).
2. **Valida e limpa**: descarta datas inválidas, quantidades ou preços negativos, valores não numéricos e linhas duplicadas, e informa quantas linhas saíram e por quê.
3. **Calcula**: faturamento, pedidos, ticket médio, itens vendidos, clientes, evolução mensal com variação %, e rankings por região, categoria, produto e cliente com participação %.
4. **Exporta**:
   - `relatorio_vendas.xlsx`: abas Resumo, Por mês, Por região, Por categoria, Top produtos, Top clientes e Vendas (dados limpos), com cabeçalho formatado e valores em R$.
   - `relatorio_vendas.html`: página única com indicadores, gráficos e tabelas, pronta para enviar por e-mail.

## Tecnologias

- Python 3.10+
- pandas (tratamento e agregação de dados)
- openpyxl (planilha Excel formatada)
- matplotlib (gráficos)
- pytest (12 testes) e ruff (lint)
- GitHub Actions (testes em Python 3.11 e 3.12 a cada push)

## Como rodar

```bash
git clone https://github.com/FelipeRibeiro9/relatorio-vendas-python.git
cd relatorio-vendas-python
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python -m relatorio_vendas --entrada dados/exemplo --saida saida
```

Opções:

| Parâmetro | Padrão | Descrição |
| --- | --- | --- |
| `--entrada` | `dados/exemplo` | Pasta com os arquivos CSV |
| `--saida` | `saida` | Pasta onde os relatórios são gravados |
| `--formato` | `ambos` | `excel`, `html` ou `ambos` |
| `--top` | `10` | Quantidade de itens nos rankings |
| `--titulo` | `Relatório de Vendas` | Título do relatório HTML |

### Formato do CSV

```csv
data;pedido;cliente;regiao;produto;categoria;quantidade;preco_unitario
05/01/2026;PED-1001;Cliente 012;Sudeste;Mouse sem fio;Periféricos;2;119,90
```

Os dados em `dados/exemplo` são fictícios, gerados por `scripts/gerar_dados_exemplo.py` (6 meses, cerca de 1.700 linhas), e incluem erros de propósito para demonstrar a limpeza.

## Estrutura

```
relatorio_vendas/
├── carregamento.py   Leitura, validação e limpeza dos CSV
├── indicadores.py    Cálculo dos KPIs e rankings
├── exportacao.py     Geração do Excel e do HTML
└── cli.py            Linha de comando
tests/                Testes com pytest
scripts/              Gerador dos dados de exemplo
```

## Testes

```bash
pip install -r requirements-dev.txt
pytest
```
