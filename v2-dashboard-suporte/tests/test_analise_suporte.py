"""Testes da análise de suporte (unittest, somente biblioteca padrão).

Rode a partir da pasta v2-dashboard-suporte/:
    python3 -m unittest discover -s tests -v
"""

import json
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import analise_suporte as analise  # noqa: E402

CABECALHO = (
    "ticket_id,data_abertura,categoria,canal,prioridade,status,equipe,"
    "tempo_resolucao_h,sla_h,sla_cumprido,satisfacao\n"
)

# Base pequena com valores conhecidos, calculados à mão:
# 6 chamados, 4 resolvidos (66,7%), tempos 2/10/20/40h (média 18h,
# mediana 15h, p90 34h), SLA 3/4 = 75%, satisfação média 4,0.
CSV_CONHECIDO = CABECALHO + """\
TK-1,2026-01-01,Acesso e senha,Portal,Crítica,Resolvido,N1,2,4,Sim,5
TK-2,2026-01-02,Acesso e senha,Telefone,Alta,Resolvido,N1,10,8,Não,3
TK-3,2026-01-03,Rede/Wi-Fi,Portal,Média,Resolvido,Infraestrutura,20,24,Sim,4
TK-4,2026-01-04,Rede/Wi-Fi,E-mail,Baixa,Em atendimento,Infraestrutura,,48,Em aberto,
TK-5,2026-02-01,Sistema lento,Portal,Média,Escalado,Sistemas,,24,Em aberto,
TK-6,2026-02-02,Sistema lento,Presencial,Baixa,Resolvido,Sistemas,40,48,Sim,4
"""


def escrever_csv(pasta: Path, conteudo: str) -> Path:
    caminho = pasta / "chamados.csv"
    caminho.write_text(conteudo, encoding="utf-8")
    return caminho


class TestAnaliseSuporte(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.pasta = Path(self.tmp.name)
        self.csv = escrever_csv(self.pasta, CSV_CONHECIDO)
        self.chamados = analise.carregar_chamados(self.csv)
        self.kpis = analise.calcular_kpis(self.chamados)

    def tearDown(self):
        self.tmp.cleanup()

    def test_carrega_e_converte_tipos(self):
        self.assertEqual(len(self.chamados), 6)
        primeiro = self.chamados[0]
        self.assertEqual(primeiro.data_abertura, date(2026, 1, 1))
        self.assertEqual(primeiro.tempo_resolucao_h, 2.0)
        self.assertTrue(primeiro.resolvido)
        self.assertIsNone(self.chamados[3].tempo_resolucao_h)

    def test_kpis_gerais(self):
        geral = self.kpis["geral"]
        self.assertEqual(geral["total_chamados"], 6)
        self.assertEqual(geral["resolvidos"], 4)
        self.assertEqual(geral["abertos"], 2)
        self.assertEqual(geral["taxa_resolucao_pct"], 66.7)
        self.assertEqual(geral["tempo_medio_resolucao_h"], 18.0)
        self.assertEqual(geral["tempo_mediano_resolucao_h"], 15.0)
        self.assertEqual(geral["tempo_p90_resolucao_h"], 34.0)
        self.assertEqual(geral["sla_cumprido_pct"], 75.0)
        self.assertEqual(geral["resolvidos_fora_do_sla"], 1)
        self.assertEqual(geral["satisfacao_media"], 4.0)
        self.assertEqual(geral["satisfacao_notas_4_ou_5_pct"], 75.0)
        self.assertEqual(geral["satisfacao_dentro_do_sla"], 4.33)
        self.assertEqual(geral["satisfacao_fora_do_sla"], 3.0)

    def test_sla_operacional_inclui_aberto_vencido(self):
        # Referência 2026-02-02: TK-4 aberto há 29 dias com SLA de 48h
        # (vencido); TK-5 aberto há 1 dia com SLA de 24h (no prazo,
        # fora do denominador operacional).
        geral = self.kpis["geral"]
        self.assertEqual(geral["resolvidos_dentro_do_sla"], 3)
        self.assertEqual(geral["sla_cumprido_pct"], 75.0)  # 3/4 resolvidos
        self.assertEqual(geral["abertos_vencidos_sla"], 1)
        self.assertEqual(geral["abertos_dentro_do_prazo_sla"], 1)
        self.assertEqual(geral["denominador_sla_operacional"], 5)
        self.assertEqual(geral["sla_operacional_pct"], 60.0)  # 3/5
        self.assertEqual(self.kpis["backlog"]["abertos_vencidos_sla"], 1)

    def test_sla_operacional_com_referencia_posterior(self):
        # Em 2026-03-02 os dois abertos já venceram: 3/(4+2) = 50%.
        kpis = analise.calcular_kpis(self.chamados, referencia=date(2026, 3, 2))
        self.assertEqual(kpis["geral"]["abertos_vencidos_sla"], 2)
        self.assertEqual(kpis["geral"]["sla_operacional_pct"], 50.0)

    def test_ultimo_mes_parcial(self):
        periodo = self.kpis["periodo"]
        self.assertEqual(periodo["ultimo_mes"], "2026-02")
        self.assertTrue(periodo["ultimo_mes_parcial"])  # dados até 02/02

    def test_backlog_usa_maior_data_como_referencia(self):
        backlog = self.kpis["backlog"]
        self.assertEqual(self.kpis["periodo"]["referencia_backlog"], "2026-02-02")
        # Abertos: TK-4 (29 dias) e TK-5 (1 dia).
        self.assertEqual(backlog["idade_media_dias"], 15.0)
        self.assertEqual(backlog["idade_maxima_dias"], 29)
        self.assertEqual(backlog["abertos_ha_mais_de_30_dias"], 0)
        self.assertEqual(
            backlog["abertos_por_status"], {"Em atendimento": 1, "Escalado": 1}
        )

    def test_backlog_com_referencia_explicita(self):
        kpis = analise.calcular_kpis(self.chamados, referencia=date(2026, 3, 2))
        self.assertEqual(kpis["backlog"]["idade_maxima_dias"], 57)
        self.assertEqual(kpis["backlog"]["abertos_ha_mais_de_30_dias"], 1)

    def test_agrupamentos(self):
        acesso = self.kpis["por_categoria"]["Acesso e senha"]
        self.assertEqual(acesso["chamados"], 2)
        self.assertEqual(acesso["sla_cumprido_pct"], 50.0)
        # Prioridade sai ordenada da mais urgente para a menos urgente.
        self.assertEqual(
            list(self.kpis["por_prioridade"]), ["Crítica", "Alta", "Média", "Baixa"]
        )
        self.assertEqual(self.kpis["por_mes"]["2026-01"]["chamados"], 4)
        self.assertEqual(self.kpis["por_mes"]["2026-02"]["resolvidos"], 1)

    def test_qualidade_dos_dados_sem_divergencia(self):
        self.assertEqual(self.kpis["qualidade_dos_dados"]["divergencias_campo_sla"], 0)

    def test_sla_recalculado_vence_campo_divergente(self):
        # Campo diz "Sim", mas 10h > SLA de 8h: não pode entrar no numerador.
        csv = CABECALHO + "TK-X,2026-01-01,Acesso e senha,Portal,Alta,Resolvido,N1,10,8,Sim,3\n"
        chamados = analise.carregar_chamados(escrever_csv(self.pasta, csv))
        kpis = analise.calcular_kpis(chamados)
        self.assertFalse(chamados[0].dentro_do_sla)
        self.assertEqual(kpis["geral"]["resolvidos_dentro_do_sla"], 0)
        self.assertEqual(kpis["geral"]["sla_cumprido_pct"], 0.0)
        self.assertEqual(kpis["qualidade_dos_dados"]["divergencias_campo_sla"], 1)

    def test_insights_tem_evidencia_e_acao(self):
        insights = analise.gerar_insights(self.kpis)
        titulos = [i["titulo"] for i in insights]
        self.assertIn("SLA fraco justamente na prioridade Alta", titulos)
        self.assertIn("Estourar o SLA custa satisfação", titulos)
        for insight in insights:
            self.assertTrue(insight["evidencia"])
            self.assertTrue(insight["acao"])

    def test_recomendacoes_nao_vazias(self):
        insights = analise.gerar_insights(self.kpis)
        recomendacoes = analise.gerar_recomendacoes(self.kpis, insights)
        self.assertGreaterEqual(len(recomendacoes), 3)
        self.assertTrue(all(isinstance(r, str) and r for r in recomendacoes))

    def test_markdown_contem_kpis_e_aviso_sintetico(self):
        resultado = analise.analisar(self.csv)
        markdown = analise.renderizar_markdown(
            resultado["kpis"], resultado["insights"], resultado["recomendacoes"]
        )
        self.assertIn("sintética", markdown)
        self.assertIn("66,7%", markdown)
        self.assertIn("SLA dos resolvidos", markdown)
        self.assertIn("SLA operacional (inclui abertos vencidos)", markdown)
        self.assertIn("mês parcial", markdown)
        self.assertIn("## Insights acionáveis", markdown)

    def test_cli_gera_markdown_e_json(self):
        saida = self.pasta / "relatorios"
        codigo = analise.main(["--csv", str(self.csv), "--saida-dir", str(saida)])
        self.assertEqual(codigo, 0)
        self.assertTrue((saida / "relatorio-operacao-suporte.md").exists())
        dados = json.loads(
            (saida / "relatorio-operacao-suporte.json").read_text(encoding="utf-8")
        )
        self.assertEqual(dados["kpis"]["geral"]["total_chamados"], 6)
        self.assertTrue(dados["insights"])

    def test_cli_csv_inexistente_retorna_erro(self):
        codigo = analise.main(["--csv", str(self.pasta / "nao-existe.csv")])
        self.assertEqual(codigo, 1)


class TestValidacao(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.pasta = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_coluna_obrigatoria_ausente(self):
        caminho = escrever_csv(self.pasta, "ticket_id,data_abertura\nTK-1,2026-01-01\n")
        with self.assertRaises(analise.ErroDeDados):
            analise.carregar_chamados(caminho)

    def test_ticket_duplicado(self):
        linha = "TK-1,2026-01-01,Acesso,Portal,Alta,Resolvido,N1,2,8,Sim,5\n"
        caminho = escrever_csv(self.pasta, CABECALHO + linha + linha)
        with self.assertRaisesRegex(analise.ErroDeDados, "duplicado"):
            analise.carregar_chamados(caminho)

    def test_data_invalida_aponta_linha(self):
        caminho = escrever_csv(
            self.pasta,
            CABECALHO + "TK-1,01/01/2026,Acesso,Portal,Alta,Resolvido,N1,2,8,Sim,5\n",
        )
        with self.assertRaisesRegex(analise.ErroDeDados, "linha 2"):
            analise.carregar_chamados(caminho)

    def test_numero_invalido(self):
        caminho = escrever_csv(
            self.pasta,
            CABECALHO + "TK-1,2026-01-01,Acesso,Portal,Alta,Resolvido,N1,abc,8,Sim,5\n",
        )
        with self.assertRaises(analise.ErroDeDados):
            analise.carregar_chamados(caminho)

    def _csv_com_campos(self, tempo="2", sla="8", satisfacao="5"):
        return escrever_csv(
            self.pasta,
            CABECALHO
            + f"TK-1,2026-01-01,Acesso,Portal,Alta,Resolvido,N1,{tempo},{sla},Sim,{satisfacao}\n",
        )

    def test_tempo_negativo_e_nao_finito_rejeitado(self):
        for tempo in ("-5", "NaN", "inf", "-inf"):
            with self.subTest(tempo=tempo):
                with self.assertRaisesRegex(
                    analise.ErroDeDados, "linha 2:.*tempo_resolucao_h"
                ):
                    analise.carregar_chamados(self._csv_com_campos(tempo=tempo))

    def test_sla_nao_finito_rejeitado(self):
        for sla in ("NaN", "inf", "-inf"):
            with self.subTest(sla=sla):
                with self.assertRaisesRegex(
                    analise.ErroDeDados, "linha 2: 'sla_h' deve ser número finito"
                ):
                    analise.carregar_chamados(self._csv_com_campos(sla=sla))

    def test_satisfacao_fora_do_dominio_rejeitada(self):
        for satisfacao in ("0", "9", "4.5", "NaN", "inf", "-inf"):
            with self.subTest(satisfacao=satisfacao):
                with self.assertRaisesRegex(
                    analise.ErroDeDados, "linha 2:.*satisfacao"
                ):
                    analise.carregar_chamados(
                        self._csv_com_campos(satisfacao=satisfacao)
                    )

    def test_limite_operacional_exato_8760h_aceito_sem_overflow(self):
        csv = CABECALHO + (
            "TK-1,2026-01-01,Acesso,Portal,Alta,Resolvido,N1,8760,8760,Sim,5\n"
            "TK-2,2026-01-02,Acesso,Portal,Alta,Resolvido,N1,8760,8760,Sim,5\n"
        )
        chamados = analise.carregar_chamados(escrever_csv(self.pasta, csv))
        kpis = analise.calcular_kpis(chamados)
        self.assertEqual(kpis["geral"]["tempo_medio_resolucao_h"], 8760.0)
        self.assertEqual(kpis["geral"]["sla_cumprido_pct"], 100.0)

    def test_acima_de_8760h_rejeitado_nos_dois_campos(self):
        casos = (
            ("tempo_resolucao_h", {"tempo": "8760.01"}),
            ("tempo_resolucao_h", {"tempo": "1e308"}),
            ("sla_h", {"sla": "8760.01"}),
            ("sla_h", {"sla": "1e308"}),
        )
        for campo, campos in casos:
            with self.subTest(campo=campo, campos=campos):
                with self.assertRaisesRegex(
                    analise.ErroDeDados,
                    rf"linha 2: '{campo}' fora da faixa operacional.*8760h",
                ):
                    analise.carregar_chamados(self._csv_com_campos(**campos))

    def test_contraexemplo_dois_1e308_rejeitado_na_carga(self):
        # Regressão da reauditoria: antes os dois valores finitos eram
        # aceitos e calcular_kpis quebrava com OverflowError na média.
        csv = CABECALHO + (
            "TK-1,2026-01-01,Acesso,Portal,Alta,Resolvido,N1,1e308,1e308,Sim,5\n"
            "TK-2,2026-01-02,Acesso,Portal,Alta,Resolvido,N1,1e308,1e308,Sim,5\n"
        )
        with self.assertRaisesRegex(
            analise.ErroDeDados, "linha 2: 'sla_h' fora da faixa operacional"
        ):
            analise.carregar_chamados(escrever_csv(self.pasta, csv))

    def test_csv_vazio(self):
        caminho = escrever_csv(self.pasta, CABECALHO)
        with self.assertRaises(analise.ErroDeDados):
            analise.carregar_chamados(caminho)


if __name__ == "__main__":
    unittest.main()
