#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Testes de unidade da sentinela checar_familia.py. Python puro (stdlib)."""
import hashlib
import os
import shutil
import sys
import tempfile
import unittest

AQUI = os.path.dirname(os.path.abspath(__file__))
COMUM = os.path.dirname(AQUI)
sys.path.insert(0, COMUM)
import checar_familia as cf

FAMILIA = "2027.1"
MOMENTO = "v1-padrao-2026-09"

COMPOSE_OK = """\
name: teste
services:
  db:
    image: ghcr.io/sudoers-ai/liga-base:DLR{FAMILIA}
  dados:
    image: ghcr.io/sudoers-ai/liga-dados:DLR{MOMENTO}
  cache:
    image: redis:7.4
""".replace("DLR", chr(36))


def sha256(caminho):
    h = hashlib.sha256()
    with open(caminho, "rb") as g:
        h.update(g.read())
    return h.hexdigest()


class Base(unittest.TestCase):
    def setUp(self):
        self.pasta = tempfile.mkdtemp(prefix="unif-comum-teste-")
        self.addCleanup(shutil.rmtree, self.pasta, ignore_errors=True)
        self._escrever("liga.versao", "FAMILIA=%s\nMOMENTO=%s\n" % (FAMILIA, MOMENTO))
        fam = os.path.join(self.pasta, "ferramentas", "familia", "liga-base")
        os.makedirs(fam)
        self._escrever("ferramentas/familia/liga-base/Dockerfile", "FROM python:3.11-slim\n")
        shutil.copy(os.path.join(COMUM, "liga.mk"), os.path.join(self.pasta, "liga.mk"))
        shutil.copy(os.path.join(COMUM, "checar_familia.py"), os.path.join(self.pasta, "checar_familia.py"))
        shutil.copy(os.path.join(COMUM, "terceiros.txt"), os.path.join(self.pasta, "terceiros.txt"))
        self._gravar_checksums()

    def _escrever(self, rel, conteudo):
        caminho = os.path.join(self.pasta, rel)
        os.makedirs(os.path.dirname(caminho), exist_ok=True)
        with open(caminho, "w", encoding="utf-8") as f:
            f.write(conteudo)

    def _gravar_checksums(self):
        rels = ["liga.mk", "checar_familia.py",
                "ferramentas/familia/liga-base/Dockerfile"]
        linhas = ["%s  %s" % (sha256(os.path.join(self.pasta, r)), r) for r in rels]
        self._escrever("ferramentas/familia/CHECKSUMS.txt", "\n".join(linhas) + "\n")

    def checar(self):
        return cf.checar(self.pasta)


class TestAprova(Base):
    def test_compose_bom_passa(self):
        self._escrever("docker-compose.yml", COMPOSE_OK)
        self.assertEqual(self.checar(), [])


def _padrao(var, valor):
    return chr(36) + "{" + var + ":-" + valor + "}"


class TestPadraoDoCompose(Base):
    """Imagem com padrao (compose que sobe sem .env)."""

    def _compose(self, familia=FAMILIA, momento=MOMENTO, extra=""):
        self._escrever("docker-compose.yml",
                       "services:\n"
                       "  db:\n    image: ghcr.io/sudoers-ai/liga-base:%s\n"
                       "  dados:\n    image: ghcr.io/sudoers-ai/liga-dados:%s\n%s"
                       % (_padrao("FAMILIA", familia), _padrao("MOMENTO", momento), extra))

    def test_padrao_igual_ao_liga_versao_passa(self):
        self._compose()
        self.assertEqual(self.checar(), [])

    def test_sem_padrao_continua_passando(self):
        self._escrever("docker-compose.yml", COMPOSE_OK)
        self.assertEqual(self.checar(), [])

    def test_familia_com_padrao_errado_reprova(self):
        self._compose(familia="2026.9")
        self.assertTrue(any("tag fora da familia" in p for p in self.checar()))
        self.assertTrue(any("padrao de FAMILIA" in p for p in self.checar()))

    def test_momento_com_padrao_errado_reprova(self):
        self._compose(momento="v9-outro")
        self.assertTrue(any("tag fora da familia" in p for p in self.checar()))

    def test_padrao_vazio_reprova(self):
        self._compose(familia="")
        self.assertTrue(self.checar())

    def test_padrao_errado_fora_da_imagem_reprova(self):
        self._compose(extra="    environment:\n      MOMENTO: %s\n" % _padrao("MOMENTO", "v9-outro"))
        self.assertTrue(any("padrao de MOMENTO" in p for p in self.checar()))

    def test_padrao_certo_fora_da_imagem_passa(self):
        self._compose(extra="    environment:\n      MOMENTO: %s\n" % _padrao("MOMENTO", MOMENTO))
        self.assertEqual(self.checar(), [])

    def test_tag_solta_continua_reprovando(self):
        self._escrever("docker-compose.yml",
                       "services:\n  db:\n    image: ghcr.io/sudoers-ai/liga-base:%s\n"
                       % _padrao("OUTRA", "2027.1"))
        self.assertTrue(any("tag fora da familia" in p for p in self.checar()))

    def test_latest_com_padrao_reprova(self):
        self._escrever("docker-compose.yml",
                       "services:\n  db:\n    image: ghcr.io/sudoers-ai/liga-base:%s\n"
                       % _padrao("FAMILIA", "latest"))
        self.assertTrue(self.checar())

    def test_terceiro_proprio_com_padrao_passa(self):
        self._escrever("terceiros.local.txt", "jornada_dados_mlops/antifraude\n")
        self._escrever("docker-compose.yml",
                       "services:\n  a:\n    image: jornada_dados_mlops/antifraude:%s\n"
                       % _padrao("VERSAO", "v1"))
        self.assertEqual(self.checar(), [])

    def test_terceiro_com_padrao_nao_vira_repo_estranho(self):
        # sem o terceiro na lista, a mensagem cita o repo sem a tag
        self._escrever("docker-compose.yml",
                       "services:\n  a:\n    image: jornada_dados_mlops/antifraude:%s\n"
                       % _padrao("VERSAO", "v1"))
        self.assertTrue(any("(jornada_dados_mlops/antifraude)" in p for p in self.checar()))

    def test_partir_imagem_com_padrao(self):
        self.assertEqual(cf.partir_imagem("ghcr.io/sudoers-ai/liga-base:" + _padrao("FAMILIA", "2027.1")),
                         ("ghcr.io/sudoers-ai/liga-base", _padrao("FAMILIA", "2027.1"), None))
        self.assertEqual(cf.partir_imagem("redis:7.4"), ("redis", "7.4", None))
        self.assertEqual(cf.partir_imagem("localhost:5000/x"), ("localhost:5000/x", None, None))


class TestReprova(Base):
    def test_sem_liga_versao(self):
        os.remove(os.path.join(self.pasta, "liga.versao"))
        self._escrever("docker-compose.yml", COMPOSE_OK)
        self.assertTrue(any("liga.versao" in p for p in self.checar()))

    def test_latest_reprova(self):
        self._escrever("docker-compose.yml",
                       "services:\n  cache:\n    image: redis:latest\n")
        self.assertTrue(any("latest" in p for p in self.checar()))

    def test_imagem_fora_da_familia(self):
        self._escrever("docker-compose.yml",
                       "services:\n  x:\n    image: postgres:16\n")
        self.assertTrue(any("fora da familia" in p for p in self.checar()))

    def test_tag_errada_na_familia(self):
        self._escrever("docker-compose.yml",
                       "services:\n  db:\n    image: ghcr.io/sudoers-ai/liga-base:2099.9\n")
        self.assertTrue(any("tag fora da familia" in p for p in self.checar()))

    def test_build_local_reprova(self):
        self._escrever("docker-compose.yml",
                       "services:\n  ferramentas:\n    build: ./ferramentas\n")
        self.assertTrue(any("build local" in p for p in self.checar()))

    def test_build_local_com_excecao_passa(self):
        self._escrever("docker-compose.yml",
                       "services:\n  antifraude:\n    build: ./exercicio\n")
        self._escrever("ferramentas/familia_excecoes.txt", "antifraude\n")
        self.assertEqual(self.checar(), [])

    def test_terceiro_sem_tag_reprova(self):
        self._escrever("docker-compose.yml",
                       "services:\n  cache:\n    image: redis\n")
        self.assertTrue(any("sem tag" in p for p in self.checar()))

    def test_terceiro_proprio_do_curso_em_local_passa(self):
        self._escrever("docker-compose.yml",
                       "services:\n  antifraude:\n    image: jornada_dados_mlops/antifraude:1.0\n")
        self.assertTrue(any("fora da familia" in p for p in self.checar()))
        self._escrever("terceiros.local.txt", "# proprios\njornada_dados_mlops/antifraude\n")
        self.assertEqual(self.checar(), [])

    def test_local_nao_afrouxa_o_resto(self):
        self._escrever("terceiros.local.txt", "jornada_dados_mlops/antifraude\n")
        self._escrever("docker-compose.yml",
                       "services:\n  a:\n    image: jornada_dados_mlops/antifraude\n")
        self.assertTrue(any("sem tag" in p for p in self.checar()))

    def test_checksum_alterado_reprova(self):
        self._escrever("docker-compose.yml", COMPOSE_OK)
        self._escrever("ferramentas/familia/liga-base/Dockerfile", "FROM python:3.12\n")
        self.assertTrue(any("alterada" in p for p in self.checar()))

    def test_sem_checksums_reprova(self):
        self._escrever("docker-compose.yml", COMPOSE_OK)
        os.remove(os.path.join(self.pasta, "ferramentas", "familia", "CHECKSUMS.txt"))
        self.assertTrue(any("CHECKSUMS" in p for p in self.checar()))

    def test_sem_compose_reprova(self):
        self.assertTrue(any("compose" in p for p in self.checar()))


if __name__ == "__main__":
    unittest.main(verbosity=2)
