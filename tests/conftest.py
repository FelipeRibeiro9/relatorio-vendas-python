import pandas as pd
import pytest


@pytest.fixture
def bruto() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "data": ["05/01/2026", "05/01/2026", "10/02/2026", "31/02/2026", "11/02/2026", "12/02/2026", "05/01/2026"],
            "pedido": ["P1", "P1", "P2", "P3", "P4", "P5", "P1"],
            "cliente": ["Ana", "Ana", "Bruno", "Ana", "Carla", "Carla", "Ana"],
            "regiao": ["sudeste", "Sudeste ", "sul", "Sul", "Sul", "Norte", "sudeste"],
            "produto": ["Mouse", "Teclado", "Mouse", "Mouse", "Teclado", "Monitor", "Mouse"],
            "categoria": ["periféricos", "Periféricos", "Periféricos", "Periféricos", "Periféricos", "Monitores", "periféricos"],
            "quantidade": ["2", "1", "3", "1", "-1", "1", "2"],
            "preco_unitario": ["100,00", "1.250,50", "100.00", "100", "200", "abc", "100,00"],
        }
    )
