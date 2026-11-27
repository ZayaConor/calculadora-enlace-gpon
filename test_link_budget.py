import unittest

from link_budget import CLASSES, Enlace, avaliar, main


class TestEnlace(unittest.TestCase):
    def test_perda_total_soma_todas_as_partes(self):
        enlace = Enlace(distancia_km=10, splitters=[8, 8], conectores=4, emendas=6)
        # fibra 2.5 + splitters 21.0 + conectores 2.0 + emendas 0.6 + margem 3.0
        self.assertAlmostEqual(enlace.perda_total(), 29.1)

    def test_enlace_curto_aprovado(self):
        enlace = Enlace(distancia_km=5, splitters=[16], conectores=4, emendas=4)
        resultado = avaliar(enlace, CLASSES["B+"])
        self.assertEqual(resultado.status, "APROVADO")
        self.assertGreater(resultado.folga, 0)

    def test_enlace_longo_reprovado_por_sinal_fraco(self):
        enlace = Enlace(distancia_km=20, splitters=[8, 8], conectores=4, emendas=10)
        resultado = avaliar(enlace, CLASSES["B+"])
        self.assertTrue(resultado.status.startswith("REPROVADO: sinal fraco"))

    def test_classe_c_mais_alcanca_mais_longe(self):
        enlace = Enlace(distancia_km=20, splitters=[8, 8], conectores=4, emendas=10)
        self.assertEqual(avaliar(enlace, CLASSES["C+"]).status, "APROVADO")

    def test_sinal_forte_demais(self):
        enlace = Enlace(distancia_km=0.1, conectores=2, margem_seguranca=0)
        resultado = avaliar(enlace, CLASSES["B+"])
        self.assertTrue(resultado.status.startswith("REPROVADO: sinal forte"))

    def test_valores_invalidos(self):
        with self.assertRaises(ValueError):
            Enlace(distancia_km=-1)
        with self.assertRaises(ValueError):
            Enlace(distancia_km=1, splitters=[3])
        with self.assertRaises(ValueError):
            Enlace(distancia_km=1, comprimento_onda=850)

    def test_linha_de_comando(self):
        codigo = main(["--distancia", "5", "--splitters", "1:16", "--conectores", "4"])
        self.assertEqual(codigo, 0)


if __name__ == "__main__":
    unittest.main()
