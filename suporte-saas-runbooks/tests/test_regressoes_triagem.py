"""Regressões: relatos comuns que a primeira versão das regras classificava mal."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from triagem_chamados import Chamado, triar  # noqa: E402


def _triar(texto):
    return triar(Chamado(id="R", titulo=texto, descricao=""))


class TestFalsosPositivos(unittest.TestCase):
    def test_caixa_de_entrada_nao_e_pdv(self):
        r = _triar("Minha caixa de entrada de e-mail não recebe mensagens")
        self.assertNotEqual(r.categoria, "PDV/Caixa")

    def test_palavra_dentro_de_outra_nao_conta(self):
        for texto in ("O computador do shopping não liga", "Preciso redefinir o papel de parede"):
            with self.subTest(texto=texto):
                self.assertNotEqual(_triar(texto).categoria, "Rede/Wi-Fi")

    def test_negacao_de_urgencia(self):
        self.assertEqual(_triar("Não é urgente, só uma dúvida").urgencia, 1)


class TestRiscoDeSeguranca(unittest.TestCase):
    def test_clique_em_phishing_escala_para_seguranca(self):
        r = _triar("Recebi e-mail suspeito pedindo minha senha e cliquei no link")
        self.assertTrue(r.escalar)
        self.assertIn("Segurança", r.destino_escalonamento)
        self.assertIn(r.prioridade, ("P1 — Crítica", "P2 — Alta"))


class TestLinkLegitimoEEmail(unittest.TestCase):
    def test_link_de_redefinir_senha_expirado_nao_e_seguranca(self):
        r = _triar("Cliquei no link de redefinir senha e ele expirou")
        self.assertFalse(r.escalar)
        self.assertNotIn("Segurança", r.destino_escalonamento)
        self.assertEqual(r.categoria, "Acesso e senha")

    def test_email_tem_categoria_e_runbook_proprios(self):
        r = _triar("Minha caixa de entrada de e-mail não recebe mensagens")
        self.assertEqual(r.categoria, "E-mail")
        self.assertEqual(r.runbook, "runbooks/07-email.md")


class TestImpacto(unittest.TestCase):
    def test_empresa_inteira_sem_email_nao_e_baixa(self):
        r = _triar("Ninguém na empresa acessa o e-mail desde cedo")
        self.assertEqual(r.impacto, 3)


if __name__ == "__main__":
    unittest.main()
