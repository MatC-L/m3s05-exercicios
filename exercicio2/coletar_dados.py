import pandas as pd
import requests
from bs4 import BeautifulSoup

URL = "https://quotes.toscrape.com/"
TIMEOUT = 10


def coletar_dados(url: str = URL) -> pd.DataFrame:
    """Coleta citações de um site de demonstração para web scraping."""
    print(f"Coletando dados de: {url}")

    resposta = requests.get(url, timeout=TIMEOUT)
    resposta.raise_for_status()

    soup = BeautifulSoup(resposta.text, "html.parser")

    registros = []
    for bloco in soup.select("div.quote"):
        citacao = bloco.select_one("span.text").get_text(strip=True)
        autor = bloco.select_one("small.author").get_text(strip=True)
        tags = [tag.get_text(strip=True) for tag in bloco.select("a.tag")]
        registros.append(
            {
                "citacao": citacao,
                "autor": autor,
                "tags": ", ".join(tags),
            }
        )

    return pd.DataFrame(registros)


if __name__ == "__main__":
    df = coletar_dados()

    print("-" * 40)
    print(df)
    print("-" * 40)
    print(f"Total de registros: {len(df)}")
