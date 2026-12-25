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


class TestNegacaoSubstantivosPonte(unittest.TestCase):
    def test_sem_evidencia_de_fraude_nao_dispara_seguranca(self):
        for texto in (
            "Sem qualquer indício de fraude.",
            "Sem evidência de fraude.",
            "Sem suspeita de fraude.",
            "Sem qualquer indício de vazamento de dados.",
            "Sem registro de fraude.",
            "Sem sinais de invasão.",
            "Não há qualquer indício de fraude.",
            "Sem qualquer tipo de evidência de fraude.",
            "Sem vestígio de vazamento.",
        ):
            with self.subTest(texto=texto):
                r = _triar(texto)
                self.assertEqual(r.prioridade, "P4 — Baixa")
                self.assertFalse(r.escalar)
                self.assertNotIn("Segurança", r.destino_escalonamento)

    def test_ponte_nao_apaga_afirmativa_em_outra_clausula(self):
        r = _triar("Sem evidência de fraude, mas recebi link suspeito.")
        self.assertTrue(r.escalar)
        self.assertIn("Segurança", r.destino_escalonamento)

        r = _triar("Sem indício de vazamento, mas houve fraude confirmada.")
        self.assertTrue(r.escalar)
        self.assertIn("Segurança", r.destino_escalonamento)

        # Palavra de conteúdo quebra a ponte: "sem dúvida" afirma o fato.
        r = _triar("Sem dúvida houve fraude.")
        self.assertTrue(r.escalar)
        self.assertIn("Segurança", r.destino_escalonamento)


class TestIndisponibilidadeGeralPdv(unittest.TestCase):
    def _assert_p1_pdv(self, texto):
        r = _triar(texto)
        self.assertEqual(r.categoria, "PDV/Caixa")
        self.assertEqual(r.impacto, 3)
        self.assertEqual(r.urgencia, 3)
        self.assertEqual(r.prioridade, "P1 — Crítica")
        self.assertTrue(r.escalar)
        self.assertIn("Operação/PDV", r.destino_escalonamento)

    def test_todos_os_pdvs_fora_do_ar_e_p1(self):
        self._assert_p1_pdv("Todos os PDVs estão fora do ar.")

    def test_nenhum_caixa_finaliza_venda_e_p1(self):
        self._assert_p1_pdv("Nenhum caixa consegue finalizar uma venda.")

    def test_variacoes_de_indisponibilidade_geral(self):
        for texto in (
            "Nenhum PDV consegue vender.",
            "Nenhum caixa consegue operar.",
            "Nenhum PDV consegue finalizar vendas.",
            "Todos os caixas indisponíveis.",
            "Todos os PDVs parados.",
            "Todos os caixas estão fora do ar.",
            "Loja sem nenhum caixa funcionando.",
            "Não há nenhum caixa funcionando.",
        ):
            with self.subTest(texto=texto):
                self._assert_p1_pdv(texto)

    def test_um_caixa_fora_do_ar_nao_e_p1(self):
        r = _triar("Um caixa fora do ar, os outros vendem.")
        self.assertEqual(r.categoria, "PDV/Caixa")
        self.assertEqual(r.impacto, 1)
        self.assertNotEqual(r.prioridade, "P1 — Crítica")
        self.assertFalse(r.escalar)

    def test_nao_sao_todos_os_caixas_fora_do_ar(self):
        r = _triar("Não são todos os caixas fora do ar, só um.")
        self.assertEqual(r.impacto, 1)
        self.assertFalse(r.escalar)


class TestNegacaoSegurancaComIntermediarias(unittest.TestCase):
    def test_ausencia_de_evidencia_com_qualificador_nao_escala(self):
        for texto in (
            "Não existe suspeita concreta de ransomware.",
            "Não há relato recente de invasão.",
            "Não há qualquer indício consistente de fraude.",
            "Não foi encontrada evidência material de vazamento.",
            "Não há prova suficiente de comprometimento.",
            "Não existe registro formal de ataque.",
            "Não há sinal concreto de ransomware.",
        ):
            with self.subTest(texto=texto):
                r = _triar(texto)
                self.assertEqual(r.prioridade, "P4 — Baixa")
                self.assertFalse(r.escalar)
                self.assertNotIn("Segurança", r.destino_escalonamento)

    def test_ponte_longa_nao_apaga_afirmativa(self):
        for texto in (
            "Sem dúvida houve fraude.",
            "Não há evidência, mas houve invasão.",
            "Não existe suspeita concreta de ransomware, mas houve comprometimento.",
        ):
            with self.subTest(texto=texto):
                r = _triar(texto)
                self.assertTrue(r.escalar)
                self.assertIn("Segurança", r.destino_escalonamento)

    def test_comprometimento_e_ataque_afirmados_escalam(self):
        for texto in ("Houve comprometimento de conta.", "Sofremos um ataque."):
            with self.subTest(texto=texto):
                r = _triar(texto)
                self.assertEqual(r.prioridade, "P2 — Alta")
                self.assertTrue(r.escalar)
                self.assertIn("Segurança", r.destino_escalonamento)


class TestSinonimosIndisponibilidadeGeral(unittest.TestCase):
    def _assert_p1_pdv(self, texto):
        r = _triar(texto)
        self.assertEqual(r.categoria, "PDV/Caixa")
        self.assertEqual(r.impacto, 3)
        self.assertEqual(r.urgencia, 3)
        self.assertEqual(r.prioridade, "P1 — Crítica")
        self.assertTrue(r.escalar)
        self.assertIn("Operação/PDV", r.destino_escalonamento)

    def test_pontos_de_venda_e_caixa_operacional(self):
        for texto in (
            "Todos os pontos de venda estão indisponíveis.",
            "Nenhum caixa está operacional.",
            "Todos os terminais de caixa estão fora do ar.",
            "Nenhum PDV está operacional.",
            "Ninguém consegue finalizar vendas.",
        ):
            with self.subTest(texto=texto):
                self._assert_p1_pdv(texto)

    def test_manutencao_terminada_com_pdvs_indisponiveis_e_p1(self):
        self._assert_p1_pdv(
            "Manutenção programada terminou, mas todos os PDVs continuam "
            "indisponíveis e ninguém consegue vender."
        )

    def test_caso_individual_e_negacao_de_abrangencia_preservados(self):
        r = _triar("Um caixa fora do ar, os outros vendem.")
        self.assertEqual(r.impacto, 1)
        self.assertFalse(r.escalar)

        r = _triar("Não são todos os caixas fora do ar, só um.")
        self.assertEqual(r.impacto, 1)
        self.assertFalse(r.escalar)


class TestPoliticaManutencaoProgramada(unittest.TestCase):
    def test_manutencao_autorizada_em_andamento_limita_a_p3_sem_escalar(self):
        r = _triar(
            "Todos os PDVs indisponíveis; manutenção programada autorizada "
            "em andamento."
        )
        self.assertEqual(r.categoria, "PDV/Caixa")
        self.assertEqual(r.impacto, 3)
        self.assertEqual(r.prioridade, "P3 — Média")
        self.assertFalse(r.escalar)
        self.assertTrue(
            any("Política de manutenção" in j for j in r.justificativas)
        )

    def test_atraso_ou_ninguem_vende_derruba_excecao_da_manutencao(self):
        for texto in (
            "Todos os PDVs indisponíveis; manutenção programada autorizada "
            "em andamento, mas atrasou.",
            "Todos os PDVs indisponíveis; manutenção programada autorizada "
            "em andamento, mas ninguém consegue vender.",
            "Todos os PDVs continuam indisponíveis após a manutenção "
            "programada autorizada.",
        ):
            with self.subTest(texto=texto):
                r = _triar(texto)
                self.assertEqual(r.prioridade, "P1 — Crítica")
                self.assertTrue(r.escalar)
                self.assertIn("Operação/PDV", r.destino_escalonamento)

    def test_manutencao_sem_autorizacao_em_andamento_nao_limita(self):
        r = _triar("Todos os PDVs indisponíveis; manutenção programada para amanhã.")
        self.assertEqual(r.prioridade, "P1 — Crítica")
        self.assertTrue(r.escalar)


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
