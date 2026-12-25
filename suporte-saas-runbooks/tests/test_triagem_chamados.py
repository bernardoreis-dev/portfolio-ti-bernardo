import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from triagem_chamados import (  # noqa: E402
    Chamado,
    classificar_categoria,
    definir_prioridade,
    ler_chamados_csv,
    normalizar,
    triar,
)


class TestNormalizacaoECategoria(unittest.TestCase):
    def test_normalizar_remove_acentos_e_pontuacao(self):
        self.assertEqual(normalizar("Integração: HTTP 500!"), "integracao http 500")

    def test_classifica_as_seis_categorias_dos_runbooks(self):
        casos = {
            "Acesso e senha": "Usuário bloqueado, não consigo logar com minha senha",
            "Sistema lento": "Sistema lento, travando e com tela branca",
            "API/Integração": "API retornou HTTP 500 no webhook de integração",
            "Impressora": "Impressora não imprime e a fila de impressão está presa",
            "Rede/Wi-Fi": "Wi-Fi caiu, estamos sem internet e a VPN não conecta",
            "PDV/Caixa": "PDV não emite cupom fiscal e o pin pad travou",
        }
        for esperado, texto in casos.items():
            with self.subTest(categoria=esperado):
                categoria, termos = classificar_categoria(texto)
                self.assertEqual(categoria, esperado)
                self.assertTrue(termos)

    def test_texto_desconhecido_cai_em_outros(self):
        categoria, termos = classificar_categoria("Quero mudar a cor do botão principal")
        self.assertEqual(categoria, "Software/Outros")
        self.assertEqual(termos, [])


class TestPrioridadeESla(unittest.TestCase):
    def test_matriz_de_prioridade(self):
        self.assertEqual(definir_prioridade(3, 3), "P1 — Crítica")
        self.assertEqual(definir_prioridade(3, 2), "P1 — Crítica")
        self.assertEqual(definir_prioridade(2, 3), "P2 — Alta")
        self.assertEqual(definir_prioridade(2, 2), "P3 — Média")
        self.assertEqual(definir_prioridade(1, 3), "P2 — Alta")
        self.assertEqual(definir_prioridade(1, 2), "P3 — Média")
        self.assertEqual(definir_prioridade(1, 1), "P4 — Baixa")

    def test_matriz_rejeita_valores_fora_da_faixa(self):
        with self.assertRaises(ValueError):
            definir_prioridade(0, 3)
        with self.assertRaises(ValueError):
            definir_prioridade(3, 4)

    def test_chamado_critico_escala_e_tem_sla_curto(self):
        resultado = triar(
            Chamado(
                id="T-1",
                titulo="Todos os caixas parados",
                descricao="Operação parada, sem vender e com fila no caixa agora.",
            )
        )
        self.assertEqual(resultado.categoria, "PDV/Caixa")
        self.assertEqual(resultado.prioridade, "P1 — Crítica")
        self.assertTrue(resultado.escalar)
        self.assertEqual(resultado.primeira_resposta_h, 0.5)
        self.assertEqual(resultado.solucao_alvo_h, 4)
        self.assertIn("N2", resultado.destino_escalonamento)

    def test_duvida_individual_nao_escala(self):
        resultado = triar(
            Chamado(
                id="T-2",
                titulo="Dúvida de permissão",
                descricao="Sem pressa, somente eu. Consigo trabalhar normalmente.",
            )
        )
        self.assertEqual(resultado.categoria, "Acesso e senha")
        self.assertEqual(resultado.prioridade, "P4 — Baixa")
        self.assertFalse(resultado.escalar)
        self.assertEqual(resultado.runbook, "runbooks/01-login-senha.md")

    def test_sinal_de_seguranca_escala_mesmo_sem_prioridade_p1(self):
        resultado = triar(
            Chamado(
                id="T-3",
                titulo="Possível vazamento de dados",
                descricao="Somente eu vi dados de clientes expostos em uma tela. Sem pressa aparente.",
            )
        )
        self.assertTrue(resultado.escalar)
        self.assertIn("Segurança da Informação", resultado.destino_escalonamento)

    def test_justificativas_sao_auditaveis(self):
        resultado = triar(
            Chamado(
                id="T-4",
                titulo="API com HTTP 401",
                descricao="Integração com token expirado para alguns usuários hoje.",
            )
        )
        texto = " ".join(resultado.justificativas)
        self.assertIn("API/Integração", texto)
        self.assertIn("Impacto", texto)
        self.assertIn("Urgência", texto)
        self.assertIn("matriz", texto)


class TestBaseSintetica(unittest.TestCase):
    def test_csv_de_exemplos_tem_doze_chamados_validos(self):
        caminho = Path(__file__).resolve().parents[1] / "exemplos_chamados_sinteticos.csv"
        chamados = ler_chamados_csv(caminho)
        self.assertEqual(len(chamados), 12)
        self.assertTrue(all(chamado.id.startswith("SIM-") for chamado in chamados))
        resultados = [triar(chamado) for chamado in chamados]
        categorias = {resultado.categoria for resultado in resultados}
        self.assertTrue(
            {
                "Acesso e senha",
                "Sistema lento",
                "API/Integração",
                "Impressora",
                "Rede/Wi-Fi",
                "PDV/Caixa",
            }.issubset(categorias)
        )
        self.assertTrue(any(resultado.escalar for resultado in resultados))
        self.assertTrue(any(not resultado.escalar for resultado in resultados))


if __name__ == "__main__":
    unittest.main()
