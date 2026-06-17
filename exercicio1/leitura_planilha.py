from pathlib import Path

import pandas as pd

PASTA = Path(__file__).parent
PLANILHA = PASTA / "dados.xlsx"

print(f"Lendo planilha: {PLANILHA.name}")

df = pd.read_excel(PLANILHA)

print("-" * 40)
print(df)
print("-" * 40)
print(f"Linhas: {len(df)}  |  Colunas: {list(df.columns)}")
print(f"Tipos:\n{df.dtypes}")
