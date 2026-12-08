"""Linha de comando: python -m relatorio_vendas --entrada dados/exemplo --saida saida"""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

from .carregamento import ErroDeArquivo, carregar_pasta
from .exportacao import exportar_excel, exportar_html, moeda
from .indicadores import calcular

log = logging.getLogger("relatorio_vendas")


def criar_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Gera relatório de vendas (Excel e HTML) a partir de arquivos CSV.")
    p.add_argument("--entrada", type=Path, default=Path("dados/exemplo"), help="pasta com os CSV de vendas")
    p.add_argument("--saida", type=Path, default=Path("saida"), help="pasta onde os relatórios serão gravados")
    p.add_argument("--formato", choices=["excel", "html", "ambos"], default="ambos")
    p.add_argument("--top", type=int, default=10, help="quantidade de itens nos rankings")
    p.add_argument("--titulo", default="Relatório de Vendas")
    return p


def main(argv: list[str] | None = None) -> int:
    args = criar_parser().parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    logging.getLogger("matplotlib").setLevel(logging.WARNING)

    try:
        carga = carregar_pasta(args.entrada)
    except ErroDeArquivo as erro:
        log.error(erro)
        return 1

    log.info("%d arquivo(s) lido(s), %d venda(s) válida(s), %d linha(s) descartada(s)",
             len(carga.arquivos_lidos), len(carga.vendas), carga.linhas_descartadas)
    for motivo, qtd in carga.motivos_descarte.items():
        log.warning("  %d linha(s) descartada(s): %s", qtd, motivo)

    ind = calcular(carga.vendas, top_n=args.top)
    args.saida.mkdir(parents=True, exist_ok=True)

    if args.formato in ("excel", "ambos"):
        log.info("Excel: %s", exportar_excel(ind, carga, args.saida / "relatorio_vendas.xlsx"))
    if args.formato in ("html", "ambos"):
        log.info("HTML: %s", exportar_html(ind, carga, args.saida / "relatorio_vendas.html", args.titulo))

    log.info("Faturamento %s em %d pedidos (ticket médio %s)", moeda(ind.faturamento), ind.pedidos, moeda(ind.ticket_medio))
    return 0


if __name__ == "__main__":
    sys.exit(main())
