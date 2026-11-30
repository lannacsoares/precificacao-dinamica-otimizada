"""Executa um notebook do começo ao fim com o Python deste ambiente e grava as saídas nele.

Uso, na pasta do projeto: .venv/Scripts/python scripts/rodar_notebook.py notebooks/A2_comparacao.ipynb
"""
import asyncio
import os
import sys

os.environ["JUPYTER_PREFER_ENV_PATH"] = "1"   # usa o kernel do .venv, onde o pacote está instalado
if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

import nbclient
import nbformat

caminho = os.path.abspath(sys.argv[1])
nb = nbformat.read(caminho, 4)
cliente = nbclient.NotebookClient(nb, kernel_name="python3", timeout=3600,
                                  resources={"metadata": {"path": os.path.dirname(caminho)}})
try:
    cliente.execute()
finally:
    nbformat.write(nb, caminho)
print("executado sem erro:", caminho)
