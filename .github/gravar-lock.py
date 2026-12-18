#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Preenche os digests das NOSSAS imagens no familia-<ciclo>.lock.

Roda depois de publicar. Para cada linha "ghcr.io/sudoers-ai/<nome>:<ciclo>"
sem digest, le o digest do registro (so leitura) e grava na segunda coluna.
Nunca mexe nas linhas de terceiros nem em linha que ja tem digest.

Uso: python3 .github/gravar-lock.py familia-2027.1.lock 2027.1
"""
import subprocess
import sys


def digest_de(ref):
    """Le o digest do registro. Devolve None se a imagem ainda nao existe
    (ex.: a liga-spark fica fora do push de ciclo e sai depois, so a mao)."""
    try:
        saida = subprocess.check_output(
            ["docker", "buildx", "imagetools", "inspect",
             "--format", "{{json .Manifest.Digest}}", ref],
            text=True,
            stderr=subprocess.DEVNULL,
        )
    except subprocess.CalledProcessError:
        return None
    return saida.strip().strip('"')


def main():
    caminho, ciclo = sys.argv[1], sys.argv[2]
    with open(caminho, encoding="utf-8") as f:
        linhas = f.readlines()

    novas = []
    for linha in linhas:
        crua = linha.rstrip("\n")
        if crua.lstrip().startswith("#") or not crua.strip():
            novas.append(linha)
            continue
        partes = crua.split()
        ref = partes[0]
        tem_digest = len(partes) > 1
        nossa = ref.startswith("ghcr.io/sudoers-ai/")
        if nossa and not tem_digest and ref.endswith(":" + ciclo):
            dig = digest_de(ref)
            if dig:
                print("lock:", ref, "->", dig)
                novas.append(ref + "  " + dig + "\n")
            else:
                print("lock: ainda nao publicada, deixo sem digest:", ref)
                novas.append(linha if linha.endswith("\n") else linha + "\n")
        else:
            novas.append(linha if linha.endswith("\n") else linha + "\n")

    with open(caminho, "w", encoding="utf-8") as f:
        f.writelines(novas)


if __name__ == "__main__":
    main()
