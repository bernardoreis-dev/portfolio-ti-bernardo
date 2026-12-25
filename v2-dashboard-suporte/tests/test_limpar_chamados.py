"""Testes da limpeza/validação de CSV (unittest, biblioteca padrão).

Rode a partir da pasta v2-dashboard-suporte/:
    python3 -m unittest discover -s tests -v
"""

import csv
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import limpar_chamados as limpeza  # noqa: E402

PASTA = Path(__file__).resolve().parent.parent


def linha(numero, **campos):
    base = {
        "ticket_id": "TK-1",
        "data_abertura": "2026-12-01",
        "categoria": "Hardware",
        "canal": "Portal",
        "prioridade": "Alta",
        "status": "Resolvido",
        "equipe": "N1",
        "tempo_resolucao_h": "2",
        "sla_h": "8",
        "sla_cumprido": "Sim",
        "satisfacao": "5",
    }
    base.update(campos)
    return numero, base


class TestLimpeza(unittest.TestCase):
    def test_normaliza_espacos_caixa_acentos_data_e_virgula(self):
        limpos, rejeitados = limpeza.limpar_linhas([
            linha(
                2,
                ticket_id=" tk-7 ",
                data_abertura="02/12/2026",
                categoria="  acesso   e senha ",
                canal="PORTAL",
                prioridade="critica",
                status="resolvido",
                equipe="n1",
                tempo_resolucao_h="6,5",
                sla_cumprido="sim",
            )
        ])
        self.assertEqual(rejeitados, [])
        registro = limpos[0]
        self.assertEqual(registro["ticket_id"], "TK-7")
        self.assertEqual(registro["data_abertura"], "2026-12-02")
        self.assertEqual(registro["categoria"], "Acesso e senha")
        self.assertEqual(registro["prioridade"], "Crítica")
        self.assertEqual(registro["equipe"], "N1")
        self.assertEqual(registro["tempo_resolucao_h"], "6.5")
        self.assertEqual(registro["sla_cumprido"], "Sim")

    def test_duplicado_rejeita_segunda_ocorrencia(self):
        limpos, rejeitados = limpeza.limpar_linhas([linha(2), linha(3)])
        self.assertEqual(len(limpos), 1)
        self.assertEqual(len(rejeitados), 1)
        self.assertEqual(rejeitados[0]["linha"], 3)
        self.assertIn("duplicado", rejeitados[0]["motivo"])

    def test_data_invalida_e_campo_vazio(self):
        _, rejeitados = limpeza.limpar_linhas([
            linha(2, data_abertura="31/02/2026"),
            linha(3, ticket_id="TK-2", categoria="  "),
            linha(4, ticket_id=""),
        ])
        motivos = [r["motivo"] for r in rejeitados]
        self.assertIn("data_abertura inválida", motivos[0])
        self.assertIn("categoria vazio", motivos[1])
        self.assertIn("ticket_id vazio", motivos[2])

    def test_numero_invalido_e_satisfacao_fora_da_faixa(self):
        _, rejeitados = limpeza.limpar_linhas([
            linha(2, tempo_resolucao_h="abc"),
            linha(3, ticket_id="TK-2", satisfacao="9"),
        ])
        self.assertIn("tempo_resolucao_h inválido", rejeitados[0]["motivo"])
        self.assertIn("satisfacao fora de 1-5", rejeitados[1]["motivo"])

    def test_numeros_nao_finitos_rejeitam_sem_derrubar_limpeza(self):
        for campo in ("sla_h", "tempo_resolucao_h", "satisfacao"):
            for valor in ("NaN", "inf", "-inf"):
                with self.subTest(campo=campo, valor=valor):
                    limpos, rejeitados = limpeza.limpar_linhas([
                        linha(2, **{campo: valor}),
                        linha(3, ticket_id="TK-2"),
                    ])
                    self.assertEqual([r["ticket_id"] for r in limpos], ["TK-2"])
                    self.assertEqual(len(rejeitados), 1)
                    self.assertEqual(rejeitados[0]["linha"], 2)
                    self.assertIn(campo, rejeitados[0]["motivo"])

    def test_limite_operacional_exato_8760h_aceito(self):
        limpos, rejeitados = limpeza.limpar_linhas([
            linha(2, tempo_resolucao_h="8760", sla_h="8760", sla_cumprido="Sim")
        ])
        self.assertEqual(rejeitados, [])
        self.assertEqual(limpos[0]["tempo_resolucao_h"], "8760")
        self.assertEqual(limpos[0]["sla_h"], "8760")

    def test_acima_de_8760h_rejeita_com_campo_e_segue_limpeza(self):
        casos = (
            ("tempo_resolucao_h", "8760.01"),
            ("tempo_resolucao_h", "1e308"),
            ("sla_h", "8760.01"),
            ("sla_h", "1e308"),
        )
        for campo, valor in casos:
            with self.subTest(campo=campo, valor=valor):
                limpos, rejeitados = limpeza.limpar_linhas([
                    linha(2, **{campo: valor}),
                    linha(3, ticket_id="TK-2"),
                ])
                self.assertEqual([r["ticket_id"] for r in limpos], ["TK-2"])
                self.assertEqual(len(rejeitados), 1)
                self.assertEqual(rejeitados[0]["linha"], 2)
                self.assertIn(campo, rejeitados[0]["motivo"])
                self.assertIn("faixa operacional", rejeitados[0]["motivo"])
                self.assertIn("8760h", rejeitados[0]["motivo"])
                self.assertIn(valor, rejeitados[0]["motivo"])

    def test_valor_fora_do_dominio(self):
        _, rejeitados = limpeza.limpar_linhas([linha(2, prioridade="Urgente")])
        self.assertIn("prioridade fora do domínio", rejeitados[0]["motivo"])

    def test_sla_incoerente_rejeita_e_ausente_e_derivado(self):
        limpos, rejeitados = limpeza.limpar_linhas([
            linha(2, tempo_resolucao_h="12", sla_cumprido="Sim"),
            linha(3, ticket_id="TK-2", tempo_resolucao_h="12", sla_cumprido=""),
        ])
        self.assertIn("incoerente", rejeitados[0]["motivo"])
        self.assertEqual(limpos[0]["sla_cumprido"], "Não")

    def test_aberto_com_tempo_ou_satisfacao_rejeita(self):
        _, rejeitados = limpeza.limpar_linhas([
            linha(2, status="Escalado", sla_cumprido="Em aberto")
        ])
        self.assertIn("aberto com tempo_resolucao_h/satisfacao", rejeitados[0]["motivo"])

    def test_exemplo_sujo_incluido(self):
        with tempfile.TemporaryDirectory() as tmp:
            saida = Path(tmp) / "limpo.csv"
            rejeitados_path = Path(tmp) / "rejeitados.csv"
            n_limpos, n_rejeitados = limpeza.limpar_csv(
                PASTA / "dados" / "exemplo_chamados_sujo.csv", saida, rejeitados_path
            )
            self.assertEqual((n_limpos, n_rejeitados), (5, 9))
            with saida.open(encoding="utf-8") as arquivo:
                registros = list(csv.DictReader(arquivo))
            self.assertEqual(
                [r["ticket_id"] for r in registros],
                ["TK-9001", "TK-9002", "TK-9003", "TK-9009", "TK-9012"],
            )
            with rejeitados_path.open(encoding="utf-8") as arquivo:
                rejeitados = list(csv.DictReader(arquivo))
            self.assertTrue(all(r["motivo"] for r in rejeitados))
            self.assertTrue(all(r["registro_original"] for r in rejeitados))

    def test_cli_gera_saidas(self):
        with tempfile.TemporaryDirectory() as tmp:
            saida = Path(tmp) / "limpo.csv"
            rejeitados_path = Path(tmp) / "rejeitados.csv"
            codigo = limpeza.main([
                "--entrada", str(PASTA / "dados" / "exemplo_chamados_sujo.csv"),
                "--saida", str(saida),
                "--rejeitados", str(rejeitados_path),
            ])
            self.assertEqual(codigo, 0)
            self.assertTrue(saida.exists())
            self.assertTrue(rejeitados_path.exists())


if __name__ == "__main__":
    unittest.main()
