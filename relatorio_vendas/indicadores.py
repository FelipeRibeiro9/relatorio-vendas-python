"""Cálculo dos indicadores do relatório."""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass
class Indicadores:
    faturamento: float
    pedidos: int
    itens_vendidos: int
    ticket_medio: float
    clientes: int
    por_mes: pd.DataFrame
    por_regiao: pd.DataFrame
    por_categoria: pd.DataFrame
    top_produtos: pd.DataFrame
    top_clientes: pd.DataFrame


def calcular(vendas: pd.DataFrame, top_n: int = 10) -> Indicadores:
    if vendas.empty:
        raise ValueError("Não há vendas válidas para calcular o relatório.")

    faturamento = round(float(vendas["valor_total"].sum()), 2)
    pedidos = int(vendas["pedido"].nunique())

    return Indicadores(
        faturamento=faturamento,
        pedidos=pedidos,
        itens_vendidos=int(vendas["quantidade"].sum()),
        ticket_medio=round(faturamento / pedidos, 2),
        clientes=int(vendas["cliente"].nunique()),
        por_mes=_por_mes(vendas),
        por_regiao=_agrupar(vendas, "regiao", faturamento),
        por_categoria=_agrupar(vendas, "categoria", faturamento),
        top_produtos=_agrupar(vendas, "produto", faturamento).head(top_n),
        top_clientes=_agrupar(vendas, "cliente", faturamento).head(top_n),
    )


def _agrupar(vendas: pd.DataFrame, coluna: str, faturamento_total: float) -> pd.DataFrame:
    tabela = (
        vendas.groupby(coluna)
        .agg(faturamento=("valor_total", "sum"), quantidade=("quantidade", "sum"), pedidos=("pedido", "nunique"))
        .sort_values("faturamento", ascending=False)
        .reset_index()
    )
    tabela["faturamento"] = tabela["faturamento"].round(2)
    tabela["participacao_%"] = (tabela["faturamento"] / faturamento_total * 100).round(1)
    return tabela


def _por_mes(vendas: pd.DataFrame) -> pd.DataFrame:
    tabela = (
        vendas.groupby("mes")
        .agg(faturamento=("valor_total", "sum"), pedidos=("pedido", "nunique"))
        .sort_index()
        .reset_index()
    )
    tabela["faturamento"] = tabela["faturamento"].round(2)
    tabela["ticket_medio"] = (tabela["faturamento"] / tabela["pedidos"]).round(2)
    tabela["variacao_%"] = (tabela["faturamento"].pct_change() * 100).round(1)
    return tabela
