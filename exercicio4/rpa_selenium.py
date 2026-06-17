import os
from datetime import datetime
from pathlib import Path

import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

PASTA = Path(__file__).parent
PLANILHA_ENTRADA = PASTA / "links_entrada.xlsx"
PASTA_SAIDA = PASTA / "saida"
TIMEOUT = 10


def gerar_novo_nome(nome_arquivo: str) -> str:
    caminho = Path(nome_arquivo)
    nome_base = caminho.stem.lower().replace(" ", "_")
    while "__" in nome_base:
        nome_base = nome_base.replace("__", "_")
    return f"{nome_base}{caminho.suffix.lower()}"


def ler_links() -> list[str]:
    df_links = pd.read_excel(PLANILHA_ENTRADA)
    return df_links["url"].tolist()


def coletar_pagina(driver: webdriver.Chrome, url: str) -> list[dict]:
    driver.get(url)

    try:
        WebDriverWait(driver, TIMEOUT).until(
            EC.any_of(
                EC.presence_of_element_located((By.CSS_SELECTOR, "div.quote")),
                EC.presence_of_element_located((By.CSS_SELECTOR, "h3.author-title")),
            )
        )
    except Exception:
        print(f"  Aviso: timeout ao carregar {url}")
        return []

    registros = []
    blocos = driver.find_elements(By.CSS_SELECTOR, "div.quote")

    for bloco in blocos:
        citacao = bloco.find_element(By.CSS_SELECTOR, "span.text").text
        autor = bloco.find_element(By.CSS_SELECTOR, "small.author").text
        tags = [tag.text for tag in bloco.find_elements(By.CSS_SELECTOR, "a.tag")]
        registros.append(
            {
                "url_origem": url,
                "citacao": citacao,
                "autor": autor,
                "tags": ", ".join(tags),
            }
        )

    return registros


def coletar_com_selenium(urls: list[str]) -> pd.DataFrame:
    options = Options()
    options.add_argument("--headless=new")

    driver = webdriver.Chrome(options=options)
    registros = []

    try:
        for url in urls:
            print(f"  Acessando: {url}")
            registros.extend(coletar_pagina(driver, url))
    finally:
        driver.quit()

    return pd.DataFrame(registros)


def salvar_planilha_formatada(df: pd.DataFrame, caminho: Path) -> Path:
    PASTA_SAIDA.mkdir(parents=True, exist_ok=True)
    df.to_excel(caminho, index=False, sheet_name="Citacoes")

    wb = load_workbook(caminho)
    ws = wb.active
    cabecalho_fill = PatternFill("solid", fgColor="4472C4")
    cabecalho_font = Font(bold=True, color="FFFFFF")

    for col in range(1, ws.max_column + 1):
        celula = ws.cell(row=1, column=col)
        celula.fill = cabecalho_fill
        celula.font = cabecalho_font
        celula.alignment = Alignment(horizontal="center")

        largura = max(
            len(str(ws.cell(row=linha, column=col).value or ""))
            for linha in range(1, ws.max_row + 1)
        )
        ws.column_dimensions[get_column_letter(col)].width = min(largura + 2, 50)

    wb.save(caminho)
    return caminho


def renomear_planilha(caminho: Path) -> Path:
    novo_nome = gerar_novo_nome(caminho.name)
    if novo_nome == caminho.name:
        return caminho

    destino = caminho.parent / novo_nome
    os.rename(caminho, destino)
    print(f"  Renomeado: {caminho.name} -> {novo_nome}")
    return destino


def main() -> None:
    print("[1/4] Lendo links da planilha...")
    urls = ler_links()
    print(f"  {len(urls)} links encontrados")

    print("[2/4] Coletando dados com Selenium...")
    df = coletar_com_selenium(urls)

    print("[3/4] Salvando planilha formatada...")
    data_hora = datetime.now().strftime("%Y-%m-%d_%H-%M")
    nome_temporario = f"Citacoes Coletadas {data_hora}.xlsx"
    caminho = salvar_planilha_formatada(df, PASTA_SAIDA / nome_temporario)

    print("[4/4] Renomeando planilha de saida...")
    caminho_final = renomear_planilha(caminho)

    print("-" * 40)
    print(df.head())
    print("-" * 40)
    print(f"Total de registros: {len(df)}")
    print(f"Planilha salva em: {caminho_final}")


if __name__ == "__main__":
    main()
