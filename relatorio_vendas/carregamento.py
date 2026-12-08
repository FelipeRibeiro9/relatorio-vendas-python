"""Leitura, validação e limpeza dos arquivos CSV de vendas."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd

COLUNAS_OBRIGATORIAS = ["data", "pedido", "cliente", "regiao", "produto", "categoria", "quantidade", "preco_unitario"]


class ErroDeArquivo(Exception):
    """Arquivo ausente ou com colunas faltando."""


@dataclass
class ResultadoCarga:
    vendas: pd.DataFrame
    arquivos_lidos: list[str] = field(default_factory=list)
    linhas_descartadas: int = 0
    motivos_descarte: dict[str, int] = field(default_factory=dict)


def carregar_pasta(pasta: Path | str, padrao: str = "*.csv") -> ResultadoCarga:
    """Lê todos os CSV da pasta, junta em um DataFrame e descarta linhas inválidas."""
    pasta = Path(pasta)
    arquivos = sorted(pasta.glob(padrao))
    if not arquivos:
        raise ErroDeArquivo(f"Nenhum arquivo {padrao} encontrado em {pasta}.")

    partes = [_ler_csv(arquivo) for arquivo in arquivos]
    bruto = pd.concat(partes, ignore_index=True)
    vendas, motivos = limpar(bruto)
    return ResultadoCarga(
        vendas=vendas,
        arquivos_lidos=[a.name for a in arquivos],
        linhas_descartadas=sum(motivos.values()),
        motivos_descarte=motivos,
    )


def _ler_csv(arquivo: Path) -> pd.DataFrame:
    # sep=None detecta ; ou , automaticamente (planilhas exportadas do Excel em pt-BR usam ;)
    df = pd.read_csv(arquivo, sep=None, engine="python", dtype=str, encoding="utf-8-sig")
    df.columns = [c.strip().lower() for c in df.columns]
    faltando = [c for c in COLUNAS_OBRIGATORIAS if c not in df.columns]
    if faltando:
        raise ErroDeArquivo(f"{arquivo.name}: colunas obrigatórias ausentes: {', '.join(faltando)}.")
    df["arquivo_origem"] = arquivo.name
    return df


def _para_numero(serie: pd.Series) -> pd.Series:
    """Aceita 1.234,56 (pt-BR) e 1234.56."""
    texto = serie.astype(str).str.strip()
    formato_br = texto.str.contains(",", regex=False)
    texto = texto.where(~formato_br, texto.str.replace(".", "", regex=False).str.replace(",", ".", regex=False))
    return pd.to_numeric(texto, errors="coerce")


def limpar(df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, int]]:
    """Converte tipos, padroniza textos e remove linhas inválidas. Retorna (dados, motivos de descarte)."""
    df = df.copy()
    motivos: dict[str, int] = {}

    def descartar(mascara: pd.Series, motivo: str) -> None:
        nonlocal df
        qtd = int(mascara.sum())
        if qtd:
            motivos[motivo] = motivos.get(motivo, 0) + qtd
            df = df[~mascara]

    for col in ["pedido", "cliente", "regiao", "produto", "categoria"]:
        df[col] = df[col].astype(str).str.strip()
    df["regiao"] = df["regiao"].str.title()
    df["categoria"] = df["categoria"].str.title()

    df["data"] = pd.to_datetime(df["data"], errors="coerce", dayfirst=True, format="mixed")
    df["quantidade"] = _para_numero(df["quantidade"])
    df["preco_unitario"] = _para_numero(df["preco_unitario"])

    descartar(df["data"].isna(), "data inválida")
    descartar(df["quantidade"].isna() | df["preco_unitario"].isna(), "número inválido")
    descartar((df["quantidade"] <= 0) | (df["preco_unitario"] <= 0), "quantidade ou preço não positivo")
    descartar(df[["pedido", "produto"]].isin(["", "nan"]).any(axis=1), "pedido ou produto vazio")

    antes = len(df)
    df = df.drop_duplicates(subset=["pedido", "produto"], keep="first")
    if len(df) < antes:
        motivos["linha duplicada"] = antes - len(df)

    df["quantidade"] = df["quantidade"].astype(int)
    df["valor_total"] = (df["quantidade"] * df["preco_unitario"]).round(2)
    df["mes"] = df["data"].dt.to_period("M").astype(str)
    return df.reset_index(drop=True), motivos
