#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Prova de fumaca da liga-jupyter: importa o que a imagem promete e confere
as versoes travadas. Sai com erro (codigo != 0) se algo nao bate."""
import sys

# pacote -> (modulo, versao_esperada). None = so confere que importa.
ESPERADO = {
    "jupyterlab": ("jupyterlab", "4.3.4"),
    "nbformat": ("nbformat", "5.10.4"),
    "nbconvert": ("nbconvert", "7.16.4"),
    "ipykernel": ("ipykernel", "6.29.5"),
    "matplotlib": ("matplotlib", "3.9.2"),
    "seaborn": ("seaborn", "0.13.2"),
    "scikit-learn": ("sklearn", "1.7.2"),
    "joblib": ("joblib", "1.4.2"),
    "scipy": ("scipy", "1.14.1"),
    "statsmodels": ("statsmodels", "0.14.4"),
    "deltalake": ("deltalake", "1.1.4"),
    "mlflow": ("mlflow", "3.18.0"),
    "skops": ("skops", "0.16.0"),
}

from importlib.metadata import version as _ver

falhas = []
for pacote, (modulo, esperada) in ESPERADO.items():
    try:
        __import__(modulo)
    except Exception as e:  # noqa: BLE001
        falhas.append(f"{pacote}: nao importa ({e})")
        continue
    if esperada is None:
        continue
    try:
        achada = _ver(pacote)
    except Exception as e:  # noqa: BLE001
        falhas.append(f"{pacote}: sem metadados de versao ({e})")
        continue
    if achada != esperada:
        falhas.append(f"{pacote}: esperado {esperada}, achado {achada}")
    else:
        print(f"ok {pacote}=={achada}")

# ruff e ferramenta de linha de comando (lint do "make ci" do curso de MLOps):
# confere a versao pela CLI, nao por import.
import subprocess  # noqa: E402

try:
    _saida = subprocess.run(
        ["ruff", "--version"], capture_output=True, text=True, check=True
    ).stdout.strip()
except Exception as e:  # noqa: BLE001
    falhas.append(f"ruff: nao executa ({e})")
else:
    if "0.17.7" not in _saida:
        falhas.append(f"ruff: esperado 0.17.7, veio {_saida!r}")
    else:
        print(f"ok {_saida}")

if falhas:
    print("\nFALHAS:")
    for f in falhas:
        print("  - " + f)
    sys.exit(1)

print("\nfumaca ok: todos os pacotes importam nas versoes travadas")
