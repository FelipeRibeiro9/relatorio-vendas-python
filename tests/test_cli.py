from pathlib import Path

from openpyxl import load_workbook

from relatorio_vendas.cli import main

EXEMPLO = Path(__file__).resolve().parent.parent / "dados" / "exemplo"


def test_gera_excel_e_html_com_os_dados_de_exemplo(tmp_path: Path):
    codigo = main(["--entrada", str(EXEMPLO), "--saida", str(tmp_path)])

    assert codigo == 0
    planilha = load_workbook(tmp_path / "relatorio_vendas.xlsx")
    assert planilha.sheetnames == ["Resumo", "Por mês", "Por região", "Por categoria", "Top produtos", "Top clientes", "Vendas"]
    html = (tmp_path / "relatorio_vendas.html").read_text(encoding="utf-8")
    assert "Faturamento" in html and "data:image/png;base64" in html


def test_pasta_inexistente_retorna_erro(tmp_path: Path):
    assert main(["--entrada", str(tmp_path / "nao-existe"), "--saida", str(tmp_path)]) == 1
