"""Gera CSVs de vendas fictícias (um por mês) em dados/exemplo, com alguns erros de propósito
para demonstrar a etapa de limpeza. Semente fixa: o resultado é sempre o mesmo."""

import csv
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(42)

PRODUTOS = {
    "Teclado mecânico ABNT2": ("Periféricos", 289.90),
    "Mouse sem fio": ("Periféricos", 119.90),
    "Headset USB": ("Periféricos", 199.50),
    "Monitor 24\" Full HD": ("Monitores", 899.00),
    "Monitor 27\" QHD": ("Monitores", 1649.00),
    "SSD NVMe 1 TB": ("Armazenamento", 449.00),
    "HD externo 2 TB": ("Armazenamento", 529.90),
    "Notebook i5 16 GB": ("Computadores", 4299.00),
    "Desktop Ryzen 7": ("Computadores", 5199.00),
    "Cadeira ergonômica": ("Mobiliário", 1290.00),
}
REGIOES = ["Sudeste", "Sul", "Nordeste", "Centro-Oeste", "Norte"]
PESO_REGIOES = [45, 22, 18, 10, 5]
CLIENTES = [f"Cliente {i:03d}" for i in range(1, 61)]

destino = Path(__file__).resolve().parent.parent / "dados" / "exemplo"
destino.mkdir(parents=True, exist_ok=True)

numero_pedido = 1000
for mes in range(1, 7):
    linhas = []
    inicio = date(2026, mes, 1)
    for _ in range(random.randint(110, 160)):
        numero_pedido += 1
        dia = inicio + timedelta(days=random.randint(0, 27))
        cliente = random.choice(CLIENTES)
        regiao = random.choices(REGIOES, PESO_REGIOES)[0]
        for produto in random.sample(list(PRODUTOS), random.randint(1, 3)):
            categoria, preco = PRODUTOS[produto]
            preco_formatado = f"{preco:.2f}".replace(".", ",")  # formato pt-BR, como sai do Excel
            linhas.append([dia.strftime("%d/%m/%Y"), f"PED-{numero_pedido}", cliente, regiao, produto,
                           categoria, random.randint(1, 4), preco_formatado])

    # erros propositais: data inválida, quantidade negativa, linha duplicada
    linhas.append(["31/02/2026", "PED-ERRO1", "Cliente 001", "Sul", "Mouse sem fio", "Periféricos", 1, "119,90"])
    linhas.append([inicio.strftime("%d/%m/%Y"), "PED-ERRO2", "Cliente 002", "Sul", "Mouse sem fio", "Periféricos", -2, "119,90"])
    linhas.append(linhas[0])

    arquivo = destino / f"vendas_2026-{mes:02d}.csv"
    with arquivo.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["data", "pedido", "cliente", "regiao", "produto", "categoria", "quantidade", "preco_unitario"])
        w.writerows(linhas)
    print(f"{arquivo.name}: {len(linhas)} linhas")
