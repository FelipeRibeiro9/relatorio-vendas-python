"""Exporta o relatório para Excel (várias abas) e HTML (com gráficos)."""

from __future__ import annotations

import base64
import io
from datetime import datetime
from html import escape
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # gera imagens sem precisar de tela
import matplotlib.pyplot as plt
import pandas as pd
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

from .carregamento import ResultadoCarga
from .indicadores import Indicadores

AZUL = "#1e3a8a"


def moeda(valor: float) -> str:
    texto = f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {texto}"


# ---------------- Excel ----------------

def exportar_excel(ind: Indicadores, carga: ResultadoCarga, destino: Path) -> Path:
    resumo = pd.DataFrame(
        {
            "Indicador": ["Faturamento", "Pedidos", "Itens vendidos", "Ticket médio", "Clientes", "Linhas descartadas"],
            "Valor": [ind.faturamento, ind.pedidos, ind.itens_vendidos, ind.ticket_medio, ind.clientes, carga.linhas_descartadas],
        }
    )
    abas = {
        "Resumo": resumo,
        "Por mês": ind.por_mes,
        "Por região": ind.por_regiao,
        "Por categoria": ind.por_categoria,
        "Top produtos": ind.top_produtos,
        "Top clientes": ind.top_clientes,
        "Vendas": carga.vendas.drop(columns=["mes"]),
    }
    with pd.ExcelWriter(destino, engine="openpyxl") as writer:
        for nome, df in abas.items():
            df.to_excel(writer, sheet_name=nome, index=False)
            _formatar_aba(writer.sheets[nome], df)
    return destino


def _formatar_aba(ws, df: pd.DataFrame) -> None:
    cabecalho = PatternFill("solid", fgColor=AZUL.lstrip("#"))
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = cabecalho
    for i, coluna in enumerate(df.columns, start=1):
        largura = max(len(str(coluna)), *(len(str(v)) for v in df[coluna].head(200))) + 2
        ws.column_dimensions[get_column_letter(i)].width = min(largura, 45)
        if coluna in ("faturamento", "valor_total", "preco_unitario", "ticket_medio"):
            for (cell,) in ws.iter_rows(min_row=2, min_col=i, max_col=i):
                cell.number_format = '"R$" #,##0.00'
    ws.freeze_panes = "A2"


# ---------------- HTML ----------------

def _grafico_base64(figura) -> str:
    buffer = io.BytesIO()
    figura.savefig(buffer, format="png", dpi=130, bbox_inches="tight")
    plt.close(figura)
    return base64.b64encode(buffer.getvalue()).decode()


MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]


def _rotulo_mes(periodo: str) -> str:
    ano, mes = periodo.split("-")
    return f"{MESES[int(mes) - 1]}/{ano[2:]}"


def _grafico_mensal(ind: Indicadores) -> str:
    fig, ax = plt.subplots(figsize=(8, 3.2))
    rotulos = [_rotulo_mes(m) for m in ind.por_mes["mes"]]
    ax.plot(rotulos, ind.por_mes["faturamento"], marker="o", color=AZUL, linewidth=2)
    ax.set_title("Faturamento por mês", loc="left", fontsize=12, fontweight="bold")
    ax.yaxis.set_major_formatter(lambda v, _: moeda(v).replace(",00", ""))
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=0.3)
    return _grafico_base64(fig)


def _grafico_barras(tabela: pd.DataFrame, coluna: str, titulo: str) -> str:
    dados = tabela.sort_values("faturamento")
    fig, ax = plt.subplots(figsize=(8, 0.45 * len(dados) + 1))
    ax.barh(dados[coluna], dados["faturamento"], color=AZUL)
    ax.set_title(titulo, loc="left", fontsize=12, fontweight="bold")
    ax.xaxis.set_major_formatter(lambda v, _: moeda(v).replace(",00", ""))
    ax.spines[["top", "right"]].set_visible(False)
    return _grafico_base64(fig)


def _tabela_html(df: pd.DataFrame) -> str:
    formatado = df.copy()
    for col in formatado.columns:
        if col in ("faturamento", "ticket_medio"):
            formatado[col] = formatado[col].map(moeda)
    return formatado.to_html(index=False, classes="tabela", border=0, na_rep="–", escape=True)


def exportar_html(ind: Indicadores, carga: ResultadoCarga, destino: Path, titulo: str = "Relatório de Vendas") -> Path:
    periodo = f"{carga.vendas['data'].min():%d/%m/%Y} a {carga.vendas['data'].max():%d/%m/%Y}"
    kpis = [
        ("Faturamento", moeda(ind.faturamento)),
        ("Pedidos", f"{ind.pedidos:,}".replace(",", ".")),
        ("Ticket médio", moeda(ind.ticket_medio)),
        ("Itens vendidos", f"{ind.itens_vendidos:,}".replace(",", ".")),
        ("Clientes", str(ind.clientes)),
    ]
    descartes = (
        ", ".join(f"{qtd} por {escape(motivo)}" for motivo, qtd in carga.motivos_descarte.items())
        if carga.motivos_descarte
        else "nenhuma"
    )

    html = f"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8"><title>{escape(titulo)}</title>
<style>
 body{{font-family:system-ui,Segoe UI,Roboto,sans-serif;margin:0;background:#f4f6fb;color:#1f2937}}
 header{{background:{AZUL};color:#fff;padding:24px 40px}} header h1{{margin:0}} header p{{margin:4px 0 0;opacity:.85}}
 main{{max-width:1000px;margin:24px auto;padding:0 16px}}
 .kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px;margin-bottom:24px}}
 .kpi{{background:#fff;border-radius:10px;padding:14px;box-shadow:0 1px 3px rgba(0,0,0,.08)}}
 .kpi span{{display:block;color:#6b7280;font-size:.85rem}} .kpi strong{{font-size:1.35rem}}
 section{{background:#fff;border-radius:10px;padding:18px;margin-bottom:18px;box-shadow:0 1px 3px rgba(0,0,0,.08)}}
 img{{max-width:100%}} .tabela{{border-collapse:collapse;width:100%;font-size:.9rem}}
 .tabela th{{text-align:left;background:#f8fafc;color:#6b7280;padding:8px}} .tabela td{{padding:8px;border-top:1px solid #e5e7eb}}
 footer{{color:#6b7280;font-size:.8rem;text-align:center;padding:20px}}
</style></head><body>
<header><h1>{escape(titulo)}</h1><p>Período: {periodo} · Arquivos: {escape(", ".join(carga.arquivos_lidos))}</p></header>
<main>
<div class="kpis">{"".join(f'<div class="kpi"><span>{n}</span><strong>{v}</strong></div>' for n, v in kpis)}</div>
<section><img alt="Faturamento por mês" src="data:image/png;base64,{_grafico_mensal(ind)}">{_tabela_html(ind.por_mes)}</section>
<section><img alt="Faturamento por região" src="data:image/png;base64,{_grafico_barras(ind.por_regiao, "regiao", "Faturamento por região")}">{_tabela_html(ind.por_regiao)}</section>
<section><img alt="Faturamento por categoria" src="data:image/png;base64,{_grafico_barras(ind.por_categoria, "categoria", "Faturamento por categoria")}"></section>
<section><h2>Top produtos</h2>{_tabela_html(ind.top_produtos)}</section>
<section><h2>Top clientes</h2>{_tabela_html(ind.top_clientes)}</section>
<p>Linhas descartadas na limpeza: {descartes}.</p>
</main>
<footer>Gerado em {datetime.now():%d/%m/%Y %H:%M} por relatorio-vendas-python</footer>
</body></html>"""
    destino.write_text(html, encoding="utf-8")
    return destino
