from pathlib import Path

import pytest

from relatorio_vendas.carregamento import ErroDeArquivo, carregar_pasta, limpar


def test_limpeza_descarta_linhas_invalidas_e_explica_o_motivo(bruto):
    vendas, motivos = limpar(bruto)

    assert len(vendas) == 3
    assert motivos == {
        "data inválida": 1,
        "número inválido": 1,
        "quantidade ou preço não positivo": 1,
        "linha duplicada": 1,
    }


def test_aceita_numero_em_formato_brasileiro_e_americano(bruto):
    vendas, _ = limpar(bruto)
    precos = dict(zip(vendas["produto"] + vendas["pedido"], vendas["preco_unitario"]))
    assert precos["TecladoP1"] == 1250.50
    assert precos["MouseP2"] == 100.00


def test_padroniza_textos_e_calcula_valor_total(bruto):
    vendas, _ = limpar(bruto)
    assert set(vendas["regiao"]) == {"Sudeste", "Sul"}
    assert vendas.loc[vendas["pedido"] == "P1", "valor_total"].sum() == pytest.approx(1450.50)
    assert list(vendas["mes"].unique()) == ["2026-01", "2026-02"]


def test_pasta_sem_csv_gera_erro(tmp_path: Path):
    with pytest.raises(ErroDeArquivo, match="Nenhum arquivo"):
        carregar_pasta(tmp_path)


def test_coluna_faltando_gera_erro_com_nome_da_coluna(tmp_path: Path):
    (tmp_path / "v.csv").write_text("data;pedido\n01/01/2026;P1\n", encoding="utf-8")
    with pytest.raises(ErroDeArquivo, match="cliente"):
        carregar_pasta(tmp_path)


def test_le_varios_arquivos_com_separador_diferente(tmp_path: Path):
    cab = "data{s}pedido{s}cliente{s}regiao{s}produto{s}categoria{s}quantidade{s}preco_unitario\n"
    (tmp_path / "a.csv").write_text(cab.format(s=";") + "01/01/2026;P1;Ana;Sul;Mouse;Perif;1;10,00\n", encoding="utf-8")
    (tmp_path / "b.csv").write_text(cab.format(s=",") + "02/02/2026,P2,Bia,Sul,Mouse,Perif,2,10.00\n", encoding="utf-8")

    carga = carregar_pasta(tmp_path)

    assert carga.arquivos_lidos == ["a.csv", "b.csv"]
    assert carga.vendas["valor_total"].sum() == pytest.approx(30.0)
