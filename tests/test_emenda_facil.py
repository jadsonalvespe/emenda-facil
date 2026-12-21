"""Testes do Emenda Fácil (unittest, só biblioteca padrão).

Rode com:  python -m unittest discover -s tests -v
"""

import io
import os
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

from emenda_facil.api import FonteIndisponivel, buscar_emendas_api
from emenda_facil.cli import main
from emenda_facil.dados import (
    carregar_emendas,
    explicar_situacao,
    filtrar,
    formatar_moeda,
    normalizar,
    relatorio_por_area,
    relatorio_por_municipio,
    relatorio_por_situacao,
    total,
)

EXEMPLO = Path(__file__).resolve().parent.parent / "examples" / "emendas_exemplo.json"


class TestDadosExemplo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.emendas = carregar_emendas(EXEMPLO)

    def test_carrega_exemplo_ficticio(self):
        self.assertEqual(len(self.emendas), 8)
        # Autores fictícios, marcados como exemplo.
        self.assertTrue(all("Exemplo" in e["autor"] for e in self.emendas))

    def test_filtro_por_municipio(self):
        petrolina = filtrar(self.emendas, municipio="Petrolina")
        self.assertEqual(len(petrolina), 4)
        self.assertEqual(total(petrolina), 5_080_000.0)

    def test_filtro_ignora_acento_e_caixa(self):
        self.assertEqual(len(filtrar(self.emendas, municipio="petrolina")), 4)
        self.assertEqual(normalizar("Saúde"), "saude")

    def test_filtro_por_area_autor_e_situacao(self):
        self.assertEqual(
            len(filtrar(self.emendas, municipio="Petrolina", area="saude")), 1
        )
        self.assertEqual(len(filtrar(self.emendas, autor="maria exemplo")), 2)
        self.assertEqual(len(filtrar(self.emendas, situacao="pago")), 2)
        self.assertEqual(
            len(filtrar(self.emendas, municipio="Petrolina", situacao="a_pagar")), 1
        )

    def test_relatorios(self):
        petrolina = filtrar(self.emendas, municipio="Petrolina")
        por_area = relatorio_por_area(petrolina)
        self.assertEqual(por_area["infraestrutura"]["valor"], 3_000_000.0)
        self.assertEqual(por_area["saude"]["quantidade"], 1)
        por_situacao = relatorio_por_situacao(petrolina)
        self.assertEqual(por_situacao["empenhado"]["valor"], 3_000_000.0)
        por_municipio = relatorio_por_municipio(self.emendas)
        self.assertEqual(por_municipio["Petrolina"]["quantidade"], 4)
        self.assertEqual(por_municipio["Juazeiro"]["valor"], 1_520_000.0)

    def test_formatacao_e_explicacao(self):
        self.assertEqual(formatar_moeda(1250000), "R$ 1.250.000,00")
        self.assertEqual(formatar_moeda(480000.5), "R$ 480.000,50")
        self.assertIn("já transferido", explicar_situacao("pago"))
        self.assertIn("reservado", explicar_situacao("empenhado"))


class TestCli(unittest.TestCase):
    def _rodar(self, argv):
        saida, erros = io.StringIO(), io.StringIO()
        with redirect_stdout(saida), redirect_stderr(erros):
            codigo = main(argv)
        return codigo, saida.getvalue(), erros.getvalue()

    def test_consultar_petrolina(self):
        codigo, saida, _ = self._rodar(["consultar", "--municipio", "Petrolina"])
        self.assertEqual(codigo, 0)
        self.assertIn("Emendas encontradas para Petrolina: 4", saida)
        self.assertIn("R$ 5.080.000,00", saida)
        self.assertIn("fictícios", saida)  # aviso de dados de exemplo

    def test_relatorio_petrolina(self):
        codigo, saida, _ = self._rodar(["relatorio", "--municipio", "Petrolina"])
        self.assertEqual(codigo, 0)
        self.assertIn("Por área:", saida)
        self.assertIn("Infraestrutura: R$ 3.000.000,00", saida)
        self.assertIn("Por situação do pagamento:", saida)

    def test_sem_resultado_nao_quebra(self):
        codigo, saida, _ = self._rodar(["consultar", "--municipio", "Cidade Inexistente"])
        self.assertEqual(codigo, 0)
        self.assertIn("Nenhuma emenda", saida)

    def test_api_sem_chave_falha_com_elegancia(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            codigo, _, erros = self._rodar(
                ["consultar", "--municipio", "Petrolina", "--fonte", "api"]
            )
        self.assertEqual(codigo, 1)
        self.assertIn("PORTAL_TRANSPARENCIA_API_KEY", erros)


class TestApi(unittest.TestCase):
    def test_sem_chave_levanta_fonte_indisponivel(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(FonteIndisponivel):
                buscar_emendas_api(municipio="Petrolina")


if __name__ == "__main__":
    unittest.main()
