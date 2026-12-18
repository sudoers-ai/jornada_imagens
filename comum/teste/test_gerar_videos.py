#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Testes de unidade do gerador de videos gerar_videos.py. Python puro (stdlib)."""
import os
import shutil
import sys
import tempfile
import unittest

AQUI = os.path.dirname(os.path.abspath(__file__))
COMUM = os.path.dirname(AQUI)
sys.path.insert(0, COMUM)
import gerar_videos as gv

CATALOGO = (
    "aaa\tAula Um\tvideos\n"
    "sho1\tCorte Um\tshorts\n"
    "sho2\tCorte Dois\tshorts\n"
    "pl1\tAula de Playlist\tplaylist:Curso X | videos\n"
)

VIDEOS_YML = (
    'canal: "@Teste"\n'
    "catalogo: videos/cat.tsv\n"
    "etapas_glob: trilha/*/README.md\n"
    "chamados_path: cenarios/{c}/chamado.md\n"
    "curso_readme: README.md\n"
    "etapas:\n"
    "  1:\n"
    "    - aaa\n"
    "    - sho1\n"
    "chamados:\n"
    "  j1:\n"
    "    - sho2\n"
    "apoio:\n"
    "  Tema A:\n"
    "    - sho1\n"
    "    - sho2\n"
    "aprofundar:\n"
    "  Tema B:\n"
    "    - pl1\n"
)


class Base(unittest.TestCase):
    def setUp(self):
        self.pasta = tempfile.mkdtemp(prefix="unif-videos-teste-")
        self.addCleanup(shutil.rmtree, self.pasta, ignore_errors=True)
        self._escrever("videos/cat.tsv", CATALOGO)
        self._escrever("videos.yml", VIDEOS_YML)
        self._escrever("trilha/01_a/README.md",
                       "# Etapa 1\n\ntexto\n\n<!-- videos:inicio -->\n<!-- videos:fim -->\n")
        self._escrever("cenarios/j1/chamado.md", "# Chamado j1\n\ncorpo\n")
        self._escrever("README.md",
                       "# Curso\n\nintro\n\n"
                       "<!-- videos:inicio apoio -->\n<!-- videos:fim apoio -->\n\n"
                       "<!-- videos:inicio aprofundar -->\n<!-- videos:fim aprofundar -->\n")

    def _escrever(self, rel, conteudo):
        caminho = os.path.join(self.pasta, rel)
        os.makedirs(os.path.dirname(caminho), exist_ok=True)
        with open(caminho, "w", encoding="utf-8") as f:
            f.write(conteudo)

    def _ler(self, rel):
        with open(os.path.join(self.pasta, rel), encoding="utf-8") as f:
            return f.read()


class TestYaml(unittest.TestCase):
    def test_parser_aninhado(self):
        d = gv.ler_yaml  # alias
        import io
        tmp = tempfile.mkdtemp()
        cam = os.path.join(tmp, "v.yml")
        with open(cam, "w", encoding="utf-8") as f:
            f.write(VIDEOS_YML)
        dados = d(cam)
        shutil.rmtree(tmp, ignore_errors=True)
        self.assertEqual(dados["canal"], "@Teste")
        self.assertEqual(dados["etapas"]["1"], ["aaa", "sho1"])
        self.assertEqual(list(dados["apoio"].keys()), ["Tema A"])
        self.assertEqual(dados["aprofundar"]["Tema B"], ["pl1"])


class TestGera(Base):
    def test_escreve_e_confere(self):
        self.assertEqual(gv.processar(self.pasta, conferir=False), 0)
        e1 = self._ler("trilha/01_a/README.md")
        self.assertIn("## 🎬 Vídeos desta etapa", e1)
        self.assertIn("[Aula Um](https://www.youtube.com/watch?v=aaa)", e1)
        self.assertIn("[Corte Um](https://www.youtube.com/shorts/sho1) — corte rápido", e1)
        cham = self._ler("cenarios/j1/chamado.md")
        self.assertIn("[Corte Dois](https://www.youtube.com/shorts/sho2) — corte rápido", cham)
        readme = self._ler("README.md")
        self.assertIn("## 📚 Material de apoio", readme)
        self.assertIn("**Tema A**", readme)
        self.assertIn("## Para aprofundar", readme)
        self.assertIn("[Aula de Playlist](https://www.youtube.com/watch?v=pl1)", readme)
        # conferir passa logo apos gerar
        self.assertEqual(gv.processar(self.pasta, conferir=True), 0)

    def test_idempotente(self):
        gv.processar(self.pasta, conferir=False)
        antes = {r: self._ler(r) for r in
                 ("trilha/01_a/README.md", "cenarios/j1/chamado.md", "README.md")}
        gv.processar(self.pasta, conferir=False)
        for r, txt in antes.items():
            self.assertEqual(self._ler(r), txt)

    def test_id_inventado_reprova(self):
        self._escrever("videos.yml", VIDEOS_YML.replace("    - aaa\n", "    - aaa\n    - NAOEXISTE\n"))
        self.assertEqual(gv.processar(self.pasta, conferir=True), 1)

    def test_edicao_a_mao_reprova(self):
        gv.processar(self.pasta, conferir=False)
        txt = self._ler("README.md").replace("Tema A", "Tema Adulterado")
        with open(os.path.join(self.pasta, "README.md"), "w", encoding="utf-8") as f:
            f.write(txt)
        self.assertEqual(gv.processar(self.pasta, conferir=True), 1)

    def test_cria_secao_sem_marcador(self):
        self._escrever("trilha/01_a/README.md", "# Etapa 1\n\nsem marcadores\n")
        self.assertEqual(gv.processar(self.pasta, conferir=False), 0)
        self.assertIn("<!-- videos:inicio -->", self._ler("trilha/01_a/README.md"))
        # e idempotente mesmo apos criar
        self.assertEqual(gv.processar(self.pasta, conferir=True), 0)

    def test_apoio_intro_generica_sem_coleta(self):
        # sem apoio_intro no videos.yml, o texto e generico (nao fala de coleta)
        gv.processar(self.pasta, conferir=False)
        readme = self._ler("README.md")
        self.assertIn("Cortes rápidos que ajudam no dia a dia.", readme)
        self.assertNotIn("da coleta", readme)

    def test_apoio_intro_do_yml(self):
        self._escrever("videos.yml", VIDEOS_YML.replace(
            "apoio:\n", 'apoio_intro: "Cortes para a ingestao."\napoio:\n'))
        gv.processar(self.pasta, conferir=False)
        self.assertIn("Cortes para a ingestao.", self._ler("README.md"))

    def test_aprofundar_intro_do_yml(self):
        self._escrever("videos.yml", VIDEOS_YML.replace(
            "aprofundar:\n", 'aprofundar_intro: "Aulas de ingestao."\naprofundar:\n'))
        gv.processar(self.pasta, conferir=False)
        self.assertIn("Aulas de ingestao.", self._ler("README.md"))

    def test_etapa_por_nome_da_pasta(self):
        # a chave da etapa pode ser o nome da pasta (robustez a insercao no meio)
        self._escrever("videos.yml", VIDEOS_YML.replace("  1:\n", "  01_a:\n"))
        self.assertEqual(gv.processar(self.pasta, conferir=False), 0)
        e1 = self._ler("trilha/01_a/README.md")
        self.assertIn("[Aula Um](https://www.youtube.com/watch?v=aaa)", e1)
        self.assertEqual(gv.processar(self.pasta, conferir=True), 0)

    def test_etapas_glob_lista_de_padroes(self):
        # etapas em pastas diferentes: etapas_glob vira lista; chave por nome da pasta
        self._escrever("outra/README.md", "# Outra etapa\n\ntexto\n")
        self._escrever("videos.yml", VIDEOS_YML.replace(
            "etapas_glob: trilha/*/README.md\n",
            "etapas_glob:\n  - trilha/*/README.md\n  - outra/README.md\n"
        ).replace("  1:\n    - aaa\n    - sho1\n",
                  "  01_a:\n    - aaa\n  outra:\n    - sho1\n"))
        self.assertEqual(gv.processar(self.pasta, conferir=False), 0)
        self.assertIn("[Aula Um](https://www.youtube.com/watch?v=aaa)",
                      self._ler("trilha/01_a/README.md"))
        outra = self._ler("outra/README.md")
        self.assertIn("## 🎬 Vídeos desta etapa", outra)
        self.assertIn("[Corte Um](https://www.youtube.com/shorts/sho1)", outra)
        self.assertNotIn("Aula Um", outra)
        self.assertEqual(gv.processar(self.pasta, conferir=True), 0)

    def test_etapas_glob_lista_com_um_padrao_aceita_numero(self):
        self._escrever("videos.yml", VIDEOS_YML.replace(
            "etapas_glob: trilha/*/README.md\n",
            "etapas_glob:\n  - trilha/*/README.md\n"))
        self.assertEqual(gv.processar(self.pasta, conferir=False), 0)
        self.assertIn("Aula Um", self._ler("trilha/01_a/README.md"))

    def test_etapas_glob_lista_recusa_numero(self):
        # com mais de um padrao a posicao seria ambigua: so o nome da pasta vale
        self._escrever("outra/README.md", "# Outra\n")
        self._escrever("videos.yml", VIDEOS_YML.replace(
            "etapas_glob: trilha/*/README.md\n",
            "etapas_glob:\n  - trilha/*/README.md\n  - outra/README.md\n"))
        self.assertEqual(gv.processar(self.pasta, conferir=False), 1)

    def test_etapas_glob_lista_nome_repetido_reprova(self):
        self._escrever("x/01_a/README.md", "# Repetida\n")
        self._escrever("videos.yml", VIDEOS_YML.replace(
            "etapas_glob: trilha/*/README.md\n",
            "etapas_glob:\n  - trilha/*/README.md\n  - x/*/README.md\n"
        ).replace("  1:\n", "  01_a:\n"))
        self.assertEqual(gv.processar(self.pasta, conferir=False), 1)

    def test_etapas_glob_lista_ordem_dos_padroes(self):
        # a posicao so vale com um glob, mas a ordem dos padroes vale para o
        # restante: o mesmo arquivo em dois padroes nao recebe a secao duas vezes
        self._escrever("videos.yml", VIDEOS_YML.replace(
            "etapas_glob: trilha/*/README.md\n",
            "etapas_glob:\n  - trilha/*/README.md\n  - trilha/01_a/README.md\n"
        ).replace("  1:\n", "  01_a:\n"))
        self.assertEqual(gv.processar(self.pasta, conferir=False), 0)
        self.assertEqual(self._ler("trilha/01_a/README.md").count("videos:inicio"), 1)

    def test_titulos_padrao_de_apoio_e_aprofundar(self):
        gv.processar(self.pasta, conferir=False)
        readme = self._ler("README.md")
        self.assertIn("## 📚 Material de apoio\n", readme)
        self.assertIn("## Para aprofundar\n", readme)

    def test_apoio_titulo_do_yml(self):
        self._escrever("videos.yml", VIDEOS_YML.replace(
            "apoio:\n", 'apoio_titulo: "## 🎬 Cortes de apoio"\napoio:\n'))
        gv.processar(self.pasta, conferir=False)
        readme = self._ler("README.md")
        self.assertIn("## 🎬 Cortes de apoio\n", readme)
        self.assertNotIn("Material de apoio", readme)
        self.assertEqual(gv.processar(self.pasta, conferir=True), 0)

    def test_aprofundar_titulo_do_yml(self):
        self._escrever("videos.yml", VIDEOS_YML.replace(
            "aprofundar:\n", 'aprofundar_titulo: "## Aulas para ir além"\naprofundar:\n'))
        gv.processar(self.pasta, conferir=False)
        readme = self._ler("README.md")
        self.assertIn("## Aulas para ir além\n", readme)
        self.assertNotIn("## Para aprofundar", readme)

    def test_sem_videos_yml_nao_faz_nada(self):
        os.remove(os.path.join(self.pasta, "videos.yml"))
        self.assertEqual(gv.processar(self.pasta, conferir=True), 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
