#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Testes de unidade do gerador de videos gerar_videos.py. Python puro (stdlib)."""
import os
import shutil
import sys
import tempfile
import unittest
from unittest import mock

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

# Catalogo do Medium: cabecalho data/titulo/url; ha linha vazia e linha sem data.
MEDIUM = (
    "data\ttitulo\turl\n"
    "14 Dec 2026\tArtigo Um: O Conceito\thttps://medium.com/@autor/artigo-um-o-conceito-7c64a1560619\n"
    "\n"
    "\tArtigo Dois sem data\thttps://medium.com/@autor/artigo-dois-%C3%A7-172bf7d74f24\n"
)
ART1 = "7c64a1560619"
ART2 = "172bf7d74f24"


class Base(unittest.TestCase):
    def setUp(self):
        self.pasta = tempfile.mkdtemp(prefix="unif-videos-teste-")
        self.addCleanup(shutil.rmtree, self.pasta, ignore_errors=True)
        self._escrever("videos/cat.tsv", CATALOGO)
        self._escrever("videos/medium.tsv", MEDIUM)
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
        self.assertIn("## 💡 Dica de apoio (grátis)", cham)
        self.assertNotIn("Vídeos que ajudam neste chamado", cham)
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


class TestArtigos(Base):
    YML_ART = (
        VIDEOS_YML.replace("catalogo: videos/cat.tsv\n",
                           "catalogo: videos/cat.tsv\ncatalogo_medium: videos/medium.tsv\n")
        + "artigos_etapas:\n  01_a:\n    - %s\n" % ART1
        + "artigos_chamados:\n  j1:\n    - %s\n" % ART2
        + "artigos_aprofundar:\n  Tema B:\n    - %s\n  Tema Novo:\n    - %s\n" % (ART1, ART2)
    )

    def test_id_do_artigo_e_o_hex_do_fim_da_url(self):
        self.assertEqual(gv.id_do_artigo("https://medium.com/@a/x-y-7c64a1560619"), "7c64a1560619")
        self.assertEqual(gv.id_do_artigo("https://medium.com/@a/x-y-7c64a1560619?source=rss"), "7c64a1560619")
        self.assertIsNone(gv.id_do_artigo("https://medium.com/@a/sem-id"))

    def test_catalogo_medium_ignora_cabecalho_e_vazias(self):
        self._escrever("videos.yml", self.YML_ART)
        cm = gv.ler_catalogo_medium(os.path.join(self.pasta, "videos/medium.tsv"))
        self.assertEqual(sorted(cm), sorted([ART1, ART2]))
        self.assertEqual(cm[ART1][0], "Artigo Um: O Conceito")

    def test_chamado_traz_dica_de_apoio_com_corte_e_artigo(self):
        self._escrever("videos.yml", self.YML_ART)
        self.assertEqual(gv.processar(self.pasta, conferir=False), 0)
        cham = self._ler("cenarios/j1/chamado.md")
        self.assertIn("## 💡 Dica de apoio (grátis)", cham)
        self.assertIn("não a resposta", cham)
        self.assertIn("[Corte Dois](https://www.youtube.com/shorts/sho2) — corte rápido", cham)
        self.assertIn("- [Artigo Dois sem data](https://medium.com/@autor/artigo-dois-%C3%A7-172bf7d74f24) — artigo", cham)
        # o corte vem antes do artigo
        self.assertLess(cham.index("Corte Dois"), cham.index("Artigo Dois"))

    def test_etapa_e_aprofundar_com_artigo(self):
        self._escrever("videos.yml", self.YML_ART)
        gv.processar(self.pasta, conferir=False)
        e1 = self._ler("trilha/01_a/README.md")
        self.assertIn("## 🎬 Vídeos e artigos desta etapa", e1)
        self.assertIn("[Artigo Um: O Conceito](https://medium.com/@autor/artigo-um-o-conceito-7c64a1560619) — artigo", e1)
        readme = self._ler("README.md")
        self.assertIn("Aulas e artigos mais longos", readme)
        # artigo no tema que ja existe: depois da aula; tema novo so de artigo
        self.assertLess(readme.index("Aula de Playlist"), readme.index("Artigo Um"))
        self.assertIn("**Tema Novo**", readme)
        self.assertEqual(gv.processar(self.pasta, conferir=True), 0)

    def test_chamado_so_com_artigo_tambem_gera_dica(self):
        self._escrever("cenarios/j2/chamado.md", "# Chamado j2\n")
        self._escrever("videos.yml", VIDEOS_YML.replace(
            "catalogo: videos/cat.tsv\n", "catalogo: videos/cat.tsv\ncatalogo_medium: videos/medium.tsv\n")
            + "artigos_chamados:\n  j2:\n    - %s\n" % ART1)
        gv.processar(self.pasta, conferir=False)
        self.assertIn("## 💡 Dica de apoio (grátis)", self._ler("cenarios/j2/chamado.md"))

    def test_artigo_fora_do_catalogo_reprova(self):
        self._escrever("videos.yml", self.YML_ART + "")
        self._escrever("videos.yml", self.YML_ART.replace(
            "artigos_chamados:\n  j1:\n    - %s" % ART2, "artigos_chamados:\n  j1:\n    - 000000000000"))
        self.assertEqual(gv.processar(self.pasta, conferir=False), 1)
        self.assertEqual(gv.processar(self.pasta, conferir=True), 1)

    def test_artigo_com_id_de_video_reprova(self):
        # um id do canal nao vale como artigo (e vice-versa)
        self._escrever("videos.yml", self.YML_ART.replace(
            "artigos_etapas:\n  01_a:\n    - %s" % ART1, "artigos_etapas:\n  01_a:\n    - sho1"))
        self.assertEqual(gv.processar(self.pasta, conferir=True), 1)

    def test_artigos_sem_catalogo_medium_reprova(self):
        self._escrever("videos.yml", VIDEOS_YML + "artigos_etapas:\n  01_a:\n    - %s\n" % ART1)
        self.assertEqual(gv.processar(self.pasta, conferir=True), 1)

    def test_sem_artigos_o_catalogo_medium_nao_e_exigido(self):
        # curso que nao usa artigos continua igual (e sem o tsv do Medium)
        os.remove(os.path.join(self.pasta, "videos/medium.tsv"))
        self.assertEqual(gv.processar(self.pasta, conferir=False), 0)
        self.assertIn("Aulas mais longas, para quem quer", self._ler("README.md"))
        self.assertEqual(gv.processar(self.pasta, conferir=True), 0)

    def test_edicao_a_mao_do_artigo_reprova(self):
        self._escrever("videos.yml", self.YML_ART)
        gv.processar(self.pasta, conferir=False)
        txt = self._ler("cenarios/j1/chamado.md").replace("Artigo Dois sem data", "Outro titulo")
        self._escrever("cenarios/j1/chamado.md", txt)
        self.assertEqual(gv.processar(self.pasta, conferir=True), 1)


# Catalogo do Medium com a coluna uso (formato do export completo). Colunas
# lidas pelo NOME do cabecalho: aqui a ordem e outra de proposito.
MEDIUM_USO = (
    "uso\tdata\turl\ttitulo\n"
    "curso\t2026-12-14\thttps://medium.com/@autor/artigo-um-o-conceito-7c64a1560619\tArtigo Um: O Conceito\n"
    "liga\t2026-12-10\thttps://medium.com/@autor/artigo-da-liga-172bf7d74f24\tArtigo da Liga\n"
    "fora\t2022-03-26\thttps://medium.com/@autor/artigo-de-opiniao-abcdef012345\tArtigo de opiniao\n"
    "ingles-duplicado\t2022-03-26\thttps://medium.com/@autor/same-article-0123456789ab\tSame article\n"
)
ART_LIGA = "172bf7d74f24"
ART_FORA = "abcdef012345"
ART_EN = "0123456789ab"


class TestUsoDoArtigo(Base):
    def setUp(self):
        super().setUp()
        self._escrever("videos/medium.tsv", MEDIUM_USO)

    def _yml(self, aid, chave="artigos_chamados:\n  j1:\n"):
        return (VIDEOS_YML.replace("catalogo: videos/cat.tsv\n",
                                   "catalogo: videos/cat.tsv\ncatalogo_medium: videos/medium.tsv\n")
                + chave + "    - %s\n" % aid)

    def test_colunas_lidas_pelo_nome_do_cabecalho(self):
        cm = gv.ler_catalogo_medium(os.path.join(self.pasta, "videos/medium.tsv"))
        self.assertEqual(cm[ART1], ("Artigo Um: O Conceito",
                                    "https://medium.com/@autor/artigo-um-o-conceito-7c64a1560619"))
        self.assertEqual(len(cm), 4)

    def test_artigo_de_curso_passa_e_gera(self):
        self._escrever("videos.yml", self._yml(ART1))
        self.assertEqual(gv.processar(self.pasta, conferir=False), 0)
        self.assertIn("[Artigo Um: O Conceito](https://medium.com/@autor/artigo-um-o-conceito-7c64a1560619) — artigo",
                      self._ler("cenarios/j1/chamado.md"))
        self.assertEqual(gv.processar(self.pasta, conferir=True), 0)

    def test_artigo_com_uso_liga_reprova_e_nao_grava(self):
        self._escrever("videos.yml", self._yml(ART_LIGA))
        antes = self._ler("cenarios/j1/chamado.md")
        self.assertEqual(gv.processar(self.pasta, conferir=True), 1)
        self.assertEqual(gv.processar(self.pasta, conferir=False), 1)
        self.assertEqual(self._ler("cenarios/j1/chamado.md"), antes)

    def test_artigo_com_uso_fora_ou_ingles_duplicado_reprova(self):
        for aid in (ART_FORA, ART_EN):
            self._escrever("videos.yml", self._yml(aid, "artigos_etapas:\n  01_a:\n"))
            self.assertEqual(gv.processar(self.pasta, conferir=True), 1, aid)
            self._escrever("videos.yml", self._yml(aid, "artigos_aprofundar:\n  Tema B:\n"))
            self.assertEqual(gv.processar(self.pasta, conferir=False), 1, aid)

    def test_mensagem_diz_o_uso_e_o_id(self):
        import contextlib
        import io
        self._escrever("videos.yml", self._yml(ART_LIGA))
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            gv.processar(self.pasta, conferir=True)
        saida = buf.getvalue()
        self.assertIn(ART_LIGA, saida)
        self.assertIn("uso 'liga'", saida)
        self.assertIn("so uso=curso", saida)
        self.assertIn("REPROVADO", saida)

    def test_id_fora_do_catalogo_continua_reprovando(self):
        self._escrever("videos.yml", self._yml("000000000000"))
        self.assertEqual(gv.processar(self.pasta, conferir=True), 1)

    def test_catalogo_sem_coluna_uso_continua_funcionando(self):
        # o catalogo antigo (data, titulo, url) vale: todo artigo e aceito
        self._escrever("videos/medium.tsv", MEDIUM)
        self._escrever("videos.yml", self._yml(ART2))
        self.assertEqual(gv.processar(self.pasta, conferir=False), 0)
        self.assertEqual(gv.processar(self.pasta, conferir=True), 0)


# Desafio Bilingue: so ingles-duplicado, mais "Why a Data Mart?" (uso=curso, em ingles).
MEDIUM_DESAFIO = (
    "data\tuso\ttitulo\turl\n"
    "2022-03-26\tingles-duplicado\tSame article\thttps://medium.com/@autor/same-article-0123456789ab\n"
    "2022-06-15\tingles-duplicado\tAnother one\thttps://medium.com/@autor/another-one-da045d46822\n"
    "2025-02-09\tcurso\tWhy a Data Mart?\thttps://medium.com/@autor/why-a-data-mart-9fc79c5e6d60\n"
    "2026-12-14\tcurso\tArtigo Um: O Conceito\thttps://medium.com/@autor/artigo-um-o-conceito-7c64a1560619\n"
    "2026-12-10\tliga\tArtigo da Liga\thttps://medium.com/@autor/artigo-da-liga-172bf7d74f24\n"
    "2022-03-26\tfora\tArtigo de opiniao\thttps://medium.com/@autor/artigo-de-opiniao-abcdef012345\n"
)
DESAFIO_TEXTO = ("🇬🇧 Desafio Bilíngue: leia este artigo em inglês e converse sobre ele com o Cogno, "
                 "em inglês, para ganhar a insígnia Bilíngue.")


class BaseDesafio(Base):
    aberta = True

    def setUp(self):
        super().setUp()
        self._escrever("videos/medium.tsv", MEDIUM_DESAFIO)
        chave = mock.patch.object(gv, "BILINGUE_ABERTA", self.aberta)
        chave.start()
        self.addCleanup(chave.stop)

    def _yml(self, ids, base=VIDEOS_YML, extra=""):
        return (base.replace("catalogo: videos/cat.tsv\n",
                             "catalogo: videos/cat.tsv\ncatalogo_medium: videos/medium.tsv\n")
                + extra + "desafio_bilingue:\n" + "".join("  - %s\n" % i for i in ids))


class TestDesafioBilingue(BaseDesafio):
    """Insignia aberta: o convite sai."""

    def test_bloco_dentro_do_para_aprofundar_com_texto_exato_e_link(self):
        self._escrever("videos.yml", self._yml(["0123456789ab"]))
        self.assertEqual(gv.processar(self.pasta, conferir=False), 0)
        readme = self._ler("README.md")
        self.assertIn(DESAFIO_TEXTO, readme)
        self.assertIn("- [Same article](https://medium.com/@autor/same-article-0123456789ab)", readme)
        ini, fim = readme.index("<!-- videos:inicio aprofundar -->"), readme.index("<!-- videos:fim aprofundar -->")
        self.assertTrue(ini < readme.index(DESAFIO_TEXTO) < fim)
        # depois dos temas da secao, e o link logo apos o texto
        self.assertLess(readme.index("Aula de Playlist"), readme.index(DESAFIO_TEXTO))
        self.assertLess(readme.index(DESAFIO_TEXTO), readme.index("Same article"))
        self.assertNotIn("token", readme.lower())

    def test_idempotente(self):
        self._escrever("videos.yml", self._yml(["0123456789ab", "da045d46822"]))
        gv.processar(self.pasta, conferir=False)
        antes = self._ler("README.md")
        self.assertEqual(gv.processar(self.pasta, conferir=False), 0)
        self.assertEqual(self._ler("README.md"), antes)
        self.assertEqual(gv.processar(self.pasta, conferir=True), 0)
        self.assertEqual(antes.count(DESAFIO_TEXTO), 1)

    def test_dois_artigos_um_texto_e_dois_links_na_ordem(self):
        self._escrever("videos.yml", self._yml(["da045d46822", "9fc79c5e6d60"]))
        gv.processar(self.pasta, conferir=False)
        readme = self._ler("README.md")
        self.assertEqual(readme.count(DESAFIO_TEXTO), 1)
        self.assertLess(readme.index("Another one"), readme.index("Why a Data Mart?"))
        self.assertIn("- [Why a Data Mart?](https://medium.com/@autor/why-a-data-mart-9fc79c5e6d60)", readme)

    def test_cria_a_secao_quando_o_curso_nao_tem_aprofundar(self):
        yml = self._yml(["0123456789ab"], base=VIDEOS_YML.replace("aprofundar:\n  Tema B:\n    - pl1\n", ""))
        self._escrever("videos.yml", yml)
        self._escrever("README.md", "# Curso\n\nintro\n")
        self.assertEqual(gv.processar(self.pasta, conferir=False), 0)
        readme = self._ler("README.md")
        self.assertIn("<!-- videos:inicio aprofundar -->\n## Para aprofundar\n\n" + DESAFIO_TEXTO, readme)
        self.assertNotIn("Aulas mais longas", readme)
        self.assertEqual(gv.processar(self.pasta, conferir=True), 0)

    def test_artigo_de_curso_comum_no_desafio_reprova_e_nao_grava(self):
        import contextlib
        import io
        for aid in ("7c64a1560619", "172bf7d74f24", "abcdef012345"):
            self._escrever("videos.yml", self._yml([aid]))
            antes = self._ler("README.md")
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                self.assertEqual(gv.processar(self.pasta, conferir=False), 1, aid)
                self.assertEqual(gv.processar(self.pasta, conferir=True), 1, aid)
            self.assertEqual(self._ler("README.md"), antes)
            self.assertIn(aid, buf.getvalue())
            self.assertIn("desafio_bilingue", buf.getvalue())
            self.assertIn("ingles-duplicado", buf.getvalue())

    def test_id_fora_do_catalogo_e_sem_catalogo_medium_reprovam(self):
        self._escrever("videos.yml", self._yml(["000000000000"]))
        self.assertEqual(gv.processar(self.pasta, conferir=True), 1)
        self._escrever("videos.yml", VIDEOS_YML + "desafio_bilingue:\n  - 0123456789ab\n")
        self.assertEqual(gv.processar(self.pasta, conferir=True), 1)

    def test_conferir_pega_edicao_a_mao_do_bloco(self):
        self._escrever("videos.yml", self._yml(["0123456789ab"]))
        gv.processar(self.pasta, conferir=False)
        self._escrever("README.md", self._ler("README.md").replace("Desafio Bilíngue", "Desafio"))
        self.assertEqual(gv.processar(self.pasta, conferir=True), 1)

    def test_convive_com_artigos_aprofundar(self):
        extra = "artigos_aprofundar:\n  Tema B:\n    - 7c64a1560619\n"
        self._escrever("videos.yml", self._yml(["0123456789ab"], extra=extra))
        self.assertEqual(gv.processar(self.pasta, conferir=False), 0)
        readme = self._ler("README.md")
        self.assertLess(readme.index("Artigo Um"), readme.index(DESAFIO_TEXTO))


class TestDesafioBilingueFechado(BaseDesafio):
    """Insignia "Em breve": o convite nao sai, e volta quando a chave ligar."""
    aberta = False

    def test_sem_convite_nem_links_e_o_resto_da_secao_fica(self):
        self._escrever("videos.yml", self._yml(["0123456789ab"]))
        self.assertEqual(gv.processar(self.pasta, conferir=False), 0)
        readme = self._ler("README.md")
        self.assertNotIn("Bilíngue", readme)
        self.assertNotIn("Same article", readme)
        self.assertIn("Aula de Playlist", readme)
        self.assertEqual(gv.processar(self.pasta, conferir=True), 0)

    def test_convite_ja_gerado_sai_e_volta_quando_abrir(self):
        self._escrever("videos.yml", self._yml(["0123456789ab"]))
        with mock.patch.object(gv, "BILINGUE_ABERTA", True):
            gv.processar(self.pasta, conferir=False)
        aberto = self._ler("README.md")
        self.assertIn(DESAFIO_TEXTO, aberto)
        self.assertEqual(gv.processar(self.pasta, conferir=True), 1)
        self.assertEqual(gv.processar(self.pasta, conferir=False), 0)
        self.assertNotIn(DESAFIO_TEXTO, self._ler("README.md"))
        with mock.patch.object(gv, "BILINGUE_ABERTA", True):
            gv.processar(self.pasta, conferir=False)
        self.assertEqual(self._ler("README.md"), aberto)

    def test_secao_que_so_tinha_o_desafio_sai_inteira(self):
        yml = self._yml(["0123456789ab"], base=VIDEOS_YML.replace("aprofundar:\n  Tema B:\n    - pl1\n", ""))
        self._escrever("videos.yml", yml)
        self._escrever("README.md", "# Curso\n\nintro\n")
        self.assertEqual(gv.processar(self.pasta, conferir=False), 0)
        readme = self._ler("README.md")
        self.assertNotIn("Para aprofundar", readme)
        self.assertNotIn("videos:inicio aprofundar", readme)

    def test_ids_do_desafio_continuam_conferidos(self):
        for aid in ("000000000000", "7c64a1560619"):
            self._escrever("videos.yml", self._yml([aid]))
            self.assertEqual(gv.processar(self.pasta, conferir=True), 1, aid)


class TestChaveBilingue(unittest.TestCase):
    def test_vem_desligada(self):
        self.assertIs(gv.BILINGUE_ABERTA, False)


class TestRegiaoOrfa(Base):
    """Arquivo que perdeu todos os itens no videos.yml perde a regiao gerada."""

    def _sem(self, *chaves):
        """VIDEOS_YML sem os blocos de topo dados (cada um vai ate o proximo de topo)."""
        saida, pulando = [], False
        for linha in VIDEOS_YML.splitlines(True):
            if linha and not linha[0].isspace():
                pulando = linha.split(":")[0] in chaves
            if not pulando:
                saida.append(linha)
        return "".join(saida)

    def _conferir(self):
        import contextlib
        import io
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = gv.processar(self.pasta, conferir=True)
        return rc, buf.getvalue()

    def test_chamado_que_perdeu_itens(self):
        gv.processar(self.pasta, conferir=False)
        self.assertIn("videos:inicio", self._ler("cenarios/j1/chamado.md"))
        self._escrever("videos.yml", self._sem("chamados"))
        rc, saida = self._conferir()
        self.assertEqual(rc, 1)
        self.assertIn("orfa", saida)
        self.assertIn(os.path.join("cenarios", "j1", "chamado.md"), saida)
        self.assertEqual(gv.processar(self.pasta, conferir=False), 0)
        self.assertEqual(self._ler("cenarios/j1/chamado.md"), "# Chamado j1\n\ncorpo\n")
        self.assertEqual(self._conferir()[0], 0)
        antes = self._ler("cenarios/j1/chamado.md")
        gv.processar(self.pasta, conferir=False)  # idempotente
        self.assertEqual(self._ler("cenarios/j1/chamado.md"), antes)

    def test_chamado_com_lista_vazia_e_chamado_fora_do_yml(self):
        gv.processar(self.pasta, conferir=False)
        self._escrever("cenarios/j2/chamado.md",
                       "# Chamado j2\n\ncorpo\n\n<!-- videos:inicio -->\nvelho\n<!-- videos:fim -->\n")
        self._escrever("videos.yml", self._sem("chamados") + "chamados:\n  j1:\n")
        rc, saida = self._conferir()
        self.assertEqual(rc, 1)
        self.assertIn("j1", saida)
        self.assertIn("j2", saida)
        gv.processar(self.pasta, conferir=False)
        self.assertEqual(self._ler("cenarios/j1/chamado.md"), "# Chamado j1\n\ncorpo\n")
        self.assertEqual(self._ler("cenarios/j2/chamado.md"), "# Chamado j2\n\ncorpo\n")

    def test_etapa_que_perdeu_itens(self):
        gv.processar(self.pasta, conferir=False)
        self._escrever("videos.yml", self._sem("etapas"))
        rc, saida = self._conferir()
        self.assertEqual(rc, 1)
        self.assertIn("orfa", saida)
        self.assertIn(os.path.join("trilha", "01_a", "README.md"), saida)
        gv.processar(self.pasta, conferir=False)
        self.assertEqual(self._ler("trilha/01_a/README.md"), "# Etapa 1\n\ntexto\n")
        self.assertEqual(self._conferir()[0], 0)

    def test_etapa_em_lista_de_padroes(self):
        self._escrever("videos.yml", VIDEOS_YML.replace(
            "etapas_glob: trilha/*/README.md\n",
            "etapas_glob:\n  - trilha/*/README.md\n  - etl/README.md\n").replace("  1:\n", "  01_a:\n"))
        self._escrever("etl/README.md", "# ETL\n\n<!-- videos:inicio -->\nvelho\n<!-- videos:fim -->\n\nrodape\n")
        rc, saida = self._conferir()
        self.assertEqual(rc, 1)
        self.assertIn(os.path.join("etl", "README.md"), saida)
        gv.processar(self.pasta, conferir=False)
        self.assertEqual(self._ler("etl/README.md"), "# ETL\n\nrodape\n")

    def test_readme_sem_apoio_e_sem_aprofundar(self):
        gv.processar(self.pasta, conferir=False)
        self._escrever("videos.yml", self._sem("apoio"))
        rc, saida = self._conferir()
        self.assertEqual(rc, 1)
        self.assertIn("apoio", saida)
        gv.processar(self.pasta, conferir=False)
        readme = self._ler("README.md")
        self.assertNotIn("videos:inicio apoio", readme)
        self.assertNotIn("Material de apoio", readme)
        self.assertNotIn("\n\n\n", readme)
        self.assertIn("<!-- videos:inicio aprofundar -->", readme)
        self.assertEqual(self._conferir()[0], 0)
        self._escrever("videos.yml", self._sem("apoio", "aprofundar"))
        gv.processar(self.pasta, conferir=False)
        self.assertEqual(self._ler("README.md"), "# Curso\n\nintro\n")
        self.assertEqual(self._conferir()[0], 0)

    def test_nao_remove_nada_fora_dos_marcadores(self):
        gv.processar(self.pasta, conferir=False)
        texto = self._ler("cenarios/j1/chamado.md")
        self._escrever("cenarios/j1/chamado.md", "ANTES\n\n" + texto + "\n## Outra secao\n\ndepois\n")
        self._escrever("videos.yml", self._sem("chamados"))
        gv.processar(self.pasta, conferir=False)
        self.assertEqual(self._ler("cenarios/j1/chamado.md"),
                         "ANTES\n\n# Chamado j1\n\ncorpo\n\n## Outra secao\n\ndepois\n")

    def test_arquivo_sem_regiao_nao_acusa(self):
        self._escrever("videos.yml", self._sem("chamados", "etapas", "apoio", "aprofundar"))
        gv.processar(self.pasta, conferir=False)
        self.assertEqual(self._conferir()[0], 0)
        self.assertEqual(self._ler("cenarios/j1/chamado.md"), "# Chamado j1\n\ncorpo\n")


class TestCatalogoCompletoDoMedium(unittest.TestCase):
    CAMINHO = os.path.join(COMUM, "videos", "medium_2026-12-18.tsv")

    def test_export_completo_tem_48_artigos_e_27_de_curso(self):
        with open(self.CAMINHO, encoding="utf-8") as f:
            linhas = [l.rstrip("\r\n").split("\t") for l in f if l.strip()]
        self.assertEqual(linhas[0], ["data", "uso", "titulo", "url"])
        usos = [l[1] for l in linhas[1:]]
        self.assertEqual(len(usos), 48)
        self.assertEqual(usos.count("curso"), 27)
        self.assertEqual(usos.count("liga"), 4)
        self.assertEqual(usos.count("fora"), 11)
        self.assertEqual(usos.count("ingles-duplicado"), 6)
        # o gerador acha o id de todos, sem repetir
        self.assertEqual(len(gv.ler_catalogo_medium(self.CAMINHO)), 48)


if __name__ == "__main__":
    unittest.main(verbosity=2)
