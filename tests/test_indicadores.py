import pytest

from relatorio_vendas.carregamento import limpar
from relatorio_vendas.indicadores import calcular


def test_indicadores_principais(bruto):
    vendas, _ = limpar(bruto)
    ind = calcular(vendas)

    assert ind.faturamento == pytest.approx(1750.50)  # 200 + 1250,50 + 300
    assert ind.pedidos == 2
    assert ind.ticket_medio == pytest.approx(875.25)
    assert ind.clientes == 2


def test_ranking_ordenado_com_participacao(bruto):
    vendas, _ = limpar(bruto)
    ind = calcular(vendas)

    assert list(ind.top_produtos["produto"]) == ["Teclado", "Mouse"]
    assert ind.por_regiao["participacao_%"].sum() == pytest.approx(100, abs=0.2)


def test_variacao_mensal(bruto):
    vendas, _ = limpar(bruto)
    mes = calcular(vendas).por_mes

    assert list(mes["mes"]) == ["2026-01", "2026-02"]
    assert mes.loc[1, "variacao_%"] == pytest.approx((300 - 1450.5) / 1450.5 * 100, abs=0.1)


def test_sem_vendas_gera_erro(bruto):
    vendas, _ = limpar(bruto)
    with pytest.raises(ValueError):
        calcular(vendas.iloc[0:0])
