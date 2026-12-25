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


class TestPdvLojaInteira(unittest.TestCase):
    def test_loja_inteira_sem_vender_e_p1_e_escala(self):
        r = _triar(
            "PDV indisponível / A loja inteira não consegue vender "
            "porque o sistema caiu."
        )
        self.assertEqual(r.categoria, "PDV/Caixa")
        self.assertEqual(r.impacto, 3)
        self.assertEqual(r.urgencia, 3)
        self.assertEqual(r.prioridade, "P1 — Crítica")
        self.assertTrue(r.escalar)
        self.assertIn("Operação/PDV", r.destino_escalonamento)


class TestNegacaoContextual(unittest.TestCase):
    def test_negacao_de_abrangencia_mantem_impacto_individual(self):
        r = _triar("Não são todos os caixas, só eu estou com problema.")
        self.assertEqual(r.impacto, 1)
        self.assertFalse(r.escalar)

    def test_negacao_de_vazamento_nao_escala_seguranca(self):
        r = _triar("Não houve vazamento de dados; foi só um teste.")
        self.assertFalse(r.escalar)
        self.assertNotIn("Segurança", r.destino_escalonamento)
        self.assertEqual(r.prioridade, "P4 — Baixa")

    def test_negacao_de_parado_mantem_urgencia_baixa(self):
        r = _triar("Não estou parado, consigo trabalhar normalmente.")
        self.assertEqual(r.urgencia, 1)
        self.assertFalse(r.escalar)

    def test_negacao_sobre_verbo_nao_dispara_seguranca(self):
        for texto in (
            "Não cliquei em link suspeito.",
            "Não recebi e-mail suspeito.",
            "Sem sinal de fraude por aqui.",
        ):
            with self.subTest(texto=texto):
                r = _triar(texto)
                self.assertFalse(r.escalar)
                self.assertNotIn("Segurança", r.destino_escalonamento)

    def test_negacao_nao_apaga_afirmativa_em_outra_clausula(self):
        r = _triar("Não é só eu: todos os caixas estão parados.")
        self.assertEqual(r.impacto, 3)
        self.assertTrue(r.escalar)

        r = _triar("Não houve vazamento, mas recebi um link suspeito.")
        self.assertTrue(r.escalar)
        self.assertIn("Segurança", r.destino_escalonamento)

    def test_expressoes_afirmativas_de_problema_continuam_contando(self):
        r = _triar("Estamos sem vender")
        self.assertEqual(r.categoria, "PDV/Caixa")
        self.assertEqual(r.impacto, 3)

        r = _triar("Não consigo vender no caixa")
        self.assertEqual(r.categoria, "PDV/Caixa")
        self.assertEqual(r.urgencia, 3)


class TestAcessoVocabulario(unittest.TestCase):
    def test_usuario_invalido_e_acesso_com_runbook_01(self):
        for texto in (
            "Não consigo acessar o sistema, aparece usuário inválido.",
            "Não consigo entrar no sistema.",
            "Quero acessar o sistema pela primeira vez.",
            "Preciso entrar no sistema com outro usuário.",
        ):
            with self.subTest(texto=texto):
                r = _triar(texto)
                self.assertEqual(r.categoria, "Acesso e senha")
                self.assertEqual(r.runbook, "runbooks/01-login-senha.md")


if __name__ == "__main__":
    unittest.main()
