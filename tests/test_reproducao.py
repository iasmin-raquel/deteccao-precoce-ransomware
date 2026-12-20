"""Verificações da análise e dos limites da regra de alerta."""
import unittest
from reproduzir import calcular, demonstrar, percentual


class TesteDados(unittest.TestCase):
    def test_distribuicao(self):
        eventos, _ = calcular()
        total = sum(eventos.values())
        self.assertEqual(total, 180017)
        self.assertEqual((eventos["moved"], eventos["deleted"]), (10000, 10000))
        self.assertEqual(percentual(20000 / total * 100), "11,11%")

    def test_execucoes(self):
        _, ensaios = calcular()
        self.assertEqual(ensaios["oficial"], (212, 11, 10000, 0.11))
        self.assertEqual(ensaios["preparacao"], (166, 13, 10000, 0.13))


class TesteDetector(unittest.TestCase):
    def test_ignora_modificacoes_e_diretorios(self):
        self.assertIsNone(demonstrar(["modified", "diretorio"] * 30))

    def test_limiar_estrito(self):
        self.assertIsNone(demonstrar(["moved"] * 20))
        self.assertEqual(demonstrar(["moved"] * 20 + ["deleted"]), 21)

    def test_limite_de_tempo_inclusivo(self):
        self.assertEqual(demonstrar(["deleted"] * 21, 25), 21)

    def test_eventos_expirados(self):
        self.assertIsNone(demonstrar(["moved"] * 21, 26))

    def test_primeiro_alerta(self):
        self.assertEqual(demonstrar(["moved", "deleted"] * 30), 21)


if __name__ == "__main__":
    unittest.main()
