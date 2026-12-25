#!/usr/bin/env python3
"""Análise de operação de suporte — Bernardo da Costa Reis (V2).

Lê um CSV de chamados, valida os dados, calcula KPIs de suporte
(volume, resolução, SLA, satisfação e backlog) e gera um relatório
em Markdown + JSON com insights acionáveis e recomendações.

Somente biblioteca padrão do Python 3.10+.

A base incluída em ``dados/`` é SINTÉTICA, criada para estudo e
portfólio. Nenhum dado real de cliente ou empresa é usado.
"""

from __future__ import annotations

import argparse
import calendar
import csv
import json
import math
import statistics
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date
from pathlib import Path

COLUNAS_OBRIGATORIAS = [
    "ticket_id",
    "data_abertura",
    "categoria",
    "canal",
    "prioridade",
    "status",
    "equipe",
    "tempo_resolucao_h",
    "sla_h",
    "sla_cumprido",
    "satisfacao",
]

STATUS_RESOLVIDO = "Resolvido"
ORDEM_PRIORIDADE = {"Crítica": 0, "Alta": 1, "Média": 2, "Baixa": 3}

# Limiares usados para transformar número em insight/recomendação.
LIMIAR_SLA_ALERTA = 80.0          # % de SLA abaixo disso vira alerta
LIMIAR_BACKLOG_ANTIGO_DIAS = 30   # chamado aberto há mais disso é "antigo"
MIN_RESOLVIDOS_PARA_RANKING = 10  # evita ranking com amostra pequena

# Faixa operacional aceita para durações de suporte. O teto de um ano
# (8760h) evita que erro de unidade/casa decimal ou valor extremo
# finito (ex.: 1e308) entre nos KPIs e cause overflow nas médias.
TEMPO_RESOLUCAO_MAX_H = 8760.0
SLA_MAX_H = 8760.0


@dataclass(frozen=True)
class Chamado:
    ticket_id: str
    data_abertura: date
    categoria: str
    canal: str
    prioridade: str
    status: str
    equipe: str
    tempo_resolucao_h: float | None
    sla_h: float
    sla_cumprido: str
    satisfacao: float | None

    @property
    def resolvido(self) -> bool:
        return self.status == STATUS_RESOLVIDO

    @property
    def dentro_do_sla(self) -> bool:
        # Recalcula pela regra tempo <= SLA; o campo sla_cumprido do CSV
        # é só conferência de qualidade, nunca fonte do KPI.
        return (
            self.tempo_resolucao_h is not None
            and self.tempo_resolucao_h <= self.sla_h
        )

    def aberto_vencido(self, referencia: date) -> bool:
        """Aberto cuja idade na referência já passou do SLA.

        A base só tem a data (sem horário) de abertura, então a idade
        é contada em dias inteiros x 24h: aproximação conservadora,
        documentada no relatório. Resolvido nunca conta aqui.
        """
        if self.resolvido:
            return False
        return (referencia - self.data_abertura).days * 24 > self.sla_h


class ErroDeDados(ValueError):
    """CSV fora do formato esperado."""


def _float_ou_none(valor: str, campo: str, linha: int) -> float | None:
    valor = (valor or "").strip()
    if not valor:
        return None
    try:
        numero = float(valor.replace(",", "."))
    except ValueError as exc:
        raise ErroDeDados(f"linha {linha}: '{campo}' não é número: {valor!r}") from exc
    if not math.isfinite(numero):
        raise ErroDeDados(
            f"linha {linha}: '{campo}' deve ser número finito: {valor!r}"
        )
    return numero


def carregar_chamados(caminho: Path) -> list[Chamado]:
    """Lê e valida o CSV. Erros apontam a linha exata do problema."""
    with caminho.open(encoding="utf-8-sig", newline="") as arquivo:
        leitor = csv.DictReader(arquivo)
        faltando = [c for c in COLUNAS_OBRIGATORIAS if c not in (leitor.fieldnames or [])]
        if faltando:
            raise ErroDeDados(f"colunas obrigatórias ausentes: {', '.join(faltando)}")

        chamados: list[Chamado] = []
        ids_vistos: set[str] = set()
        for numero_linha, linha in enumerate(leitor, start=2):
            ticket_id = (linha["ticket_id"] or "").strip()
            if not ticket_id:
                raise ErroDeDados(f"linha {numero_linha}: ticket_id vazio")
            if ticket_id in ids_vistos:
                raise ErroDeDados(f"linha {numero_linha}: ticket_id duplicado: {ticket_id}")
            ids_vistos.add(ticket_id)

            try:
                abertura = date.fromisoformat((linha["data_abertura"] or "").strip())
            except ValueError as exc:
                raise ErroDeDados(
                    f"linha {numero_linha}: data_abertura inválida: {linha['data_abertura']!r}"
                ) from exc

            sla_h = _float_ou_none(linha["sla_h"], "sla_h", numero_linha)
            if sla_h is None or not 0 < sla_h <= SLA_MAX_H:
                raise ErroDeDados(
                    f"linha {numero_linha}: 'sla_h' fora da faixa operacional "
                    f"(> 0 e <= {SLA_MAX_H:g}h): {linha['sla_h']!r}"
                )

            tempo_resolucao_h = _float_ou_none(
                linha["tempo_resolucao_h"], "tempo_resolucao_h", numero_linha
            )
            if tempo_resolucao_h is not None and not (
                0 <= tempo_resolucao_h <= TEMPO_RESOLUCAO_MAX_H
            ):
                raise ErroDeDados(
                    f"linha {numero_linha}: 'tempo_resolucao_h' fora da faixa "
                    f"operacional (0 a {TEMPO_RESOLUCAO_MAX_H:g}h): "
                    f"{linha['tempo_resolucao_h']!r}"
                )

            satisfacao = _float_ou_none(
                linha["satisfacao"], "satisfacao", numero_linha
            )
            if satisfacao is not None and (
                satisfacao != int(satisfacao) or not 1 <= satisfacao <= 5
            ):
                raise ErroDeDados(
                    f"linha {numero_linha}: satisfacao deve ser inteiro "
                    f"de 1 a 5 ou vazia: {linha['satisfacao']!r}"
                )

            chamados.append(
                Chamado(
                    ticket_id=ticket_id,
                    data_abertura=abertura,
                    categoria=(linha["categoria"] or "").strip(),
                    canal=(linha["canal"] or "").strip(),
                    prioridade=(linha["prioridade"] or "").strip(),
                    status=(linha["status"] or "").strip(),
                    equipe=(linha["equipe"] or "").strip(),
                    tempo_resolucao_h=tempo_resolucao_h,
                    sla_h=sla_h,
                    sla_cumprido=(linha["sla_cumprido"] or "").strip(),
                    satisfacao=satisfacao,
                )
            )

    if not chamados:
        raise ErroDeDados("CSV sem nenhum chamado")
    return chamados


def _pct(parte: int, total: int) -> float | None:
    return round(100.0 * parte / total, 1) if total else None


def _media(valores: list[float]) -> float | None:
    return round(statistics.fmean(valores), 2) if valores else None


def _percentil(valores: list[float], p: float) -> float | None:
    """Percentil por interpolação linear (mesma ideia do Excel PERCENTILE.INC)."""
    if not valores:
        return None
    ordenados = sorted(valores)
    if len(ordenados) == 1:
        return round(ordenados[0], 2)
    posicao = (len(ordenados) - 1) * p
    inferior = int(posicao)
    superior = min(inferior + 1, len(ordenados) - 1)
    fracao = posicao - inferior
    return round(ordenados[inferior] + fracao * (ordenados[superior] - ordenados[inferior]), 2)


def _resumo_grupo(chamados: list[Chamado]) -> dict:
    resolvidos = [c for c in chamados if c.resolvido]
    tempos = [c.tempo_resolucao_h for c in resolvidos if c.tempo_resolucao_h is not None]
    notas = [c.satisfacao for c in resolvidos if c.satisfacao is not None]
    return {
        "chamados": len(chamados),
        "resolvidos": len(resolvidos),
        "abertos": len(chamados) - len(resolvidos),
        "taxa_resolucao_pct": _pct(len(resolvidos), len(chamados)),
        "tempo_medio_resolucao_h": _media(tempos),
        "sla_cumprido_pct": _pct(sum(c.dentro_do_sla for c in resolvidos), len(resolvidos)),
        "satisfacao_media": _media(notas),
    }


def _agrupar(chamados: list[Chamado], chave) -> dict[str, dict]:
    grupos: dict[str, list[Chamado]] = defaultdict(list)
    for chamado in chamados:
        grupos[chave(chamado)].append(chamado)
    return {nome: _resumo_grupo(itens) for nome, itens in grupos.items()}


def calcular_kpis(chamados: list[Chamado], referencia: date | None = None) -> dict:
    """Calcula todos os KPIs. ``referencia`` é a data de corte do backlog.

    Sem referência informada, usa a maior data de abertura da base —
    assim o resultado é reproduzível e não depende do dia da execução.
    """
    referencia = referencia or max(c.data_abertura for c in chamados)
    resolvidos = [c for c in chamados if c.resolvido]
    abertos = [c for c in chamados if not c.resolvido]
    tempos = [c.tempo_resolucao_h for c in resolvidos if c.tempo_resolucao_h is not None]
    notas = [c.satisfacao for c in resolvidos if c.satisfacao is not None]
    idades_backlog = [(referencia - c.data_abertura).days for c in abertos]

    # Dois SLAs diferentes (não confundir):
    # - resolvidos: dentro do prazo / resolvidos (ignora a fila);
    # - operacional: dentro do prazo / (resolvidos + abertos vencidos
    #   na referência). Aberto ainda dentro do prazo fica fora do
    #   denominador, porque ainda pode cumprir o SLA.
    resolvidos_dentro_sla = sum(c.dentro_do_sla for c in resolvidos)
    abertos_vencidos = [c for c in abertos if c.aberto_vencido(referencia)]
    denominador_operacional = len(resolvidos) + len(abertos_vencidos)
    fim_base = max(c.data_abertura for c in chamados)
    ultimo_dia_do_mes = calendar.monthrange(fim_base.year, fim_base.month)[1]

    # Qualidade do dado: o campo sla_cumprido bate com tempo <= sla_h?
    divergencias_sla = sum(
        1
        for c in resolvidos
        if c.tempo_resolucao_h is not None
        and (c.tempo_resolucao_h <= c.sla_h) != (c.sla_cumprido == "Sim")
    )

    por_prioridade = _agrupar(chamados, lambda c: c.prioridade)
    por_prioridade = dict(
        sorted(por_prioridade.items(), key=lambda item: ORDEM_PRIORIDADE.get(item[0], 99))
    )
    por_categoria = dict(
        sorted(
            _agrupar(chamados, lambda c: c.categoria).items(),
            key=lambda item: item[1]["chamados"],
            reverse=True,
        )
    )
    por_mes = dict(sorted(_agrupar(chamados, lambda c: c.data_abertura.strftime("%Y-%m")).items()))

    notas_dentro = [c.satisfacao for c in resolvidos if c.dentro_do_sla and c.satisfacao is not None]
    notas_fora = [c.satisfacao for c in resolvidos if not c.dentro_do_sla and c.satisfacao is not None]

    return {
        "periodo": {
            "inicio": min(c.data_abertura for c in chamados).isoformat(),
            "fim": fim_base.isoformat(),
            "referencia_backlog": referencia.isoformat(),
            # A cobertura termina antes do fim do último mês: tratar
            # esse mês como parcial ao comparar volumes mensais
            # (nesta base, dezembro/2026 vai só até 23/12).
            "ultimo_mes": fim_base.strftime("%Y-%m"),
            "ultimo_mes_parcial": fim_base.day < ultimo_dia_do_mes,
        },
        "geral": {
            "total_chamados": len(chamados),
            "resolvidos": len(resolvidos),
            "abertos": len(abertos),
            "taxa_resolucao_pct": _pct(len(resolvidos), len(chamados)),
            "tempo_medio_resolucao_h": _media(tempos),
            "tempo_mediano_resolucao_h": _percentil(tempos, 0.5),
            "tempo_p90_resolucao_h": _percentil(tempos, 0.9),
            # SLA dos resolvidos (denominador: só resolvidos).
            "sla_cumprido_pct": _pct(resolvidos_dentro_sla, len(resolvidos)),
            "resolvidos_dentro_do_sla": resolvidos_dentro_sla,
            "resolvidos_fora_do_sla": sum(1 for c in resolvidos if not c.dentro_do_sla),
            # SLA operacional (denominador: resolvidos + abertos
            # vencidos na referência; aberto dentro do prazo fora).
            "abertos_vencidos_sla": len(abertos_vencidos),
            "abertos_dentro_do_prazo_sla": len(abertos) - len(abertos_vencidos),
            "denominador_sla_operacional": denominador_operacional,
            "sla_operacional_pct": _pct(resolvidos_dentro_sla, denominador_operacional),
            "satisfacao_media": _media(notas),
            "satisfacao_notas_4_ou_5_pct": _pct(sum(1 for n in notas if n >= 4), len(notas)),
            "satisfacao_dentro_do_sla": _media(notas_dentro),
            "satisfacao_fora_do_sla": _media(notas_fora),
        },
        "backlog": {
            "abertos_por_status": dict(Counter(c.status for c in abertos).most_common()),
            "abertos_por_prioridade": dict(
                sorted(
                    Counter(c.prioridade for c in abertos).items(),
                    key=lambda item: ORDEM_PRIORIDADE.get(item[0], 99),
                )
            ),
            "idade_media_dias": _media([float(i) for i in idades_backlog]),
            "idade_maxima_dias": max(idades_backlog) if idades_backlog else None,
            f"abertos_ha_mais_de_{LIMIAR_BACKLOG_ANTIGO_DIAS}_dias": sum(
                1 for i in idades_backlog if i > LIMIAR_BACKLOG_ANTIGO_DIAS
            ),
            "abertos_vencidos_sla": len(abertos_vencidos),
            "abertos_dentro_do_prazo_sla": len(abertos) - len(abertos_vencidos),
        },
        "qualidade_dos_dados": {
            "divergencias_campo_sla": divergencias_sla,
            "resolvidos_sem_tempo": sum(1 for c in resolvidos if c.tempo_resolucao_h is None),
            "resolvidos_sem_satisfacao": sum(1 for c in resolvidos if c.satisfacao is None),
        },
        "por_categoria": por_categoria,
        "por_prioridade": por_prioridade,
        "por_equipe": _agrupar(chamados, lambda c: c.equipe),
        "por_canal": _agrupar(chamados, lambda c: c.canal),
        "por_mes": por_mes,
    }


def gerar_insights(kpis: dict) -> list[dict]:
    """Transforma KPIs em insights com evidência numérica e ação sugerida."""
    insights: list[dict] = []
    geral = kpis["geral"]
    total = geral["total_chamados"]

    # 0) O SLA dos resolvidos esconde a fila vencida: mostrar os dois.
    if geral["abertos_vencidos_sla"]:
        insights.append(
            {
                "titulo": "SLA dos resolvidos esconde a fila vencida",
                "evidencia": (
                    f"O SLA dos resolvidos é {_fmt(geral['sla_cumprido_pct'], '%')} "
                    f"({geral['resolvidos_dentro_do_sla']}/{geral['resolvidos']}), mas há "
                    f"{geral['abertos_vencidos_sla']} chamados abertos já vencidos na "
                    f"referência {kpis['periodo']['referencia_backlog']}. Incluindo-os, o "
                    f"SLA operacional cai para {_fmt(geral['sla_operacional_pct'], '%')} "
                    f"({geral['resolvidos_dentro_do_sla']}/"
                    f"{geral['denominador_sla_operacional']})."
                ),
                "acao": (
                    "Reportar os dois indicadores juntos e tratar aberto vencido como "
                    "SLA já estourado na gestão diária da fila, não como problema futuro."
                ),
            }
        )

    # 1) Concentração de demanda nas categorias do topo.
    categorias = list(kpis["por_categoria"].items())
    if len(categorias) >= 2:
        top2 = categorias[:2]
        volume_top2 = sum(dados["chamados"] for _, dados in top2)
        insights.append(
            {
                "titulo": "Demanda concentrada em poucas categorias",
                "evidencia": (
                    f"{top2[0][0]} ({top2[0][1]['chamados']}) e {top2[1][0]} "
                    f"({top2[1][1]['chamados']}) somam {volume_top2} de {total} chamados "
                    f"({_fmt(_pct(volume_top2, total), '%')})."
                ),
                "acao": (
                    "Atacar a causa raiz dessas duas categorias (base de conhecimento, "
                    "autoatendimento e checklist de triagem) reduz mais volume do que "
                    "melhorias genéricas na operação inteira."
                ),
            }
        )

    # 2) Prioridades urgentes com SLA fraco são o risco mais caro.
    for prioridade in ("Crítica", "Alta"):
        dados = kpis["por_prioridade"].get(prioridade)
        if dados and dados["sla_cumprido_pct"] is not None and dados["sla_cumprido_pct"] < LIMIAR_SLA_ALERTA:
            insights.append(
                {
                    "titulo": f"SLA fraco justamente na prioridade {prioridade}",
                    "evidencia": (
                        f"Só {_fmt(dados['sla_cumprido_pct'], '%')} dos {dados['resolvidos']} chamados "
                        f"de prioridade {prioridade} resolvidos cumpriram o SLA e ainda há "
                        f"{dados['abertos']} abertos nessa prioridade."
                    ),
                    "acao": (
                        "Criar fila expressa com dono e alerta antes do vencimento "
                        "(ex.: 50% e 80% do SLA) e revisar se a classificação de "
                        "prioridade na triagem está correta."
                    ),
                }
            )

    # 3) Categorias que mais estouram SLA (com amostra mínima).
    candidatas = [
        (nome, dados)
        for nome, dados in categorias
        if dados["resolvidos"] >= MIN_RESOLVIDOS_PARA_RANKING
        and dados["sla_cumprido_pct"] is not None
        and dados["sla_cumprido_pct"] < LIMIAR_SLA_ALERTA
    ]
    if candidatas:
        piores = sorted(candidatas, key=lambda item: item[1]["sla_cumprido_pct"])[:3]
        lista = ", ".join(
            f"{nome} ({_fmt(dados['sla_cumprido_pct'], '%')})" for nome, dados in piores
        )
        insights.append(
            {
                "titulo": "Categorias que mais estouram o SLA",
                "evidencia": f"Menores cumprimentos de SLA: {lista}.",
                "acao": (
                    "Mapear onde esses chamados esperam (fila, aprovação, peça, retorno "
                    "do usuário) e criar roteiro de primeiro atendimento para cada uma; "
                    "se a espera for externa, registrar o motivo no chamado."
                ),
            }
        )

    # 4) Backlog envelhecido.
    backlog = kpis["backlog"]
    antigos = backlog[f"abertos_ha_mais_de_{LIMIAR_BACKLOG_ANTIGO_DIAS}_dias"]
    if geral["abertos"] and antigos:
        insights.append(
            {
                "titulo": "Backlog envelhecido",
                "evidencia": (
                    f"{antigos} de {geral['abertos']} chamados abertos têm mais de "
                    f"{LIMIAR_BACKLOG_ANTIGO_DIAS} dias (idade média "
                    f"{_fmt(backlog['idade_media_dias'])} dias, máxima "
                    f"{backlog['idade_maxima_dias']} dias na data de referência "
                    f"{kpis['periodo']['referencia_backlog']})."
                ),
                "acao": (
                    "Mutirão de backlog começando pelos mais antigos e pelos de maior "
                    "prioridade, com decisão explícita para cada um: resolver, escalar "
                    "com prazo ou fechar com retorno ao usuário."
                ),
            }
        )

    # 5) Equipe com maior fila aberta.
    if kpis["por_equipe"]:
        equipe, dados = max(kpis["por_equipe"].items(), key=lambda item: item[1]["abertos"])
        if dados["abertos"]:
            insights.append(
                {
                    "titulo": "Fila aberta concentrada em uma equipe",
                    "evidencia": (
                        f"{equipe} concentra {dados['abertos']} dos {geral['abertos']} "
                        f"chamados abertos, com taxa de resolução de "
                        f"{_fmt(dados['taxa_resolucao_pct'], '%')}."
                    ),
                    "acao": (
                        "Rebalancear a distribuição ou reforçar temporariamente essa fila "
                        "e revisar os escalados dela antes de abrir novos atendimentos."
                    ),
                }
            )

    # 6) Custo do SLA estourado na satisfação.
    dentro, fora = geral["satisfacao_dentro_do_sla"], geral["satisfacao_fora_do_sla"]
    if dentro is not None and fora is not None and dentro > fora:
        insights.append(
            {
                "titulo": "Estourar o SLA custa satisfação",
                "evidencia": (
                    f"Satisfação média de {_fmt(dentro)}/5 dentro do SLA contra {_fmt(fora)}/5 fora "
                    f"dele ({geral['resolvidos_fora_do_sla']} resolvidos fora do prazo)."
                ),
                "acao": (
                    "Priorizar aviso proativo ao usuário quando o prazo estiver em risco: "
                    "mesmo sem resolver, comunicação reduz o impacto percebido do atraso."
                ),
            }
        )

    # 7) Qualidade do dado sustenta (ou derruba) o indicador.
    qualidade = kpis["qualidade_dos_dados"]
    if qualidade["divergencias_campo_sla"] == 0:
        insights.append(
            {
                "titulo": "Base consistente para medir SLA",
                "evidencia": (
                    "Nenhuma divergência entre o campo sla_cumprido e a regra "
                    "tempo_resolucao_h <= sla_h nos chamados resolvidos."
                ),
                "acao": (
                    "Manter essa conferência automática na rotina: indicador confiável "
                    "é pré-requisito para cobrar meta de qualquer equipe."
                ),
            }
        )
    else:
        insights.append(
            {
                "titulo": "Divergência no campo de SLA",
                "evidencia": (
                    f"{qualidade['divergencias_campo_sla']} chamados resolvidos têm "
                    "sla_cumprido diferente da regra tempo_resolucao_h <= sla_h."
                ),
                "acao": (
                    "Corrigir a origem do campo (automação do sistema de chamados) antes "
                    "de usar o SLA para meta ou cobrança."
                ),
            }
        )

    return insights


def gerar_recomendacoes(kpis: dict, insights: list[dict]) -> list[str]:
    """Plano de ação curto, derivado dos insights encontrados."""
    recomendacoes = [
        "Revisar diariamente a fila por prioridade e idade (não só por ordem de chegada), "
        "começando por Crítica/Alta perto do vencimento do SLA.",
        "Registrar motivo de espera em todo chamado parado (usuário, fornecedor, aprovação) "
        "para separar atraso da equipe de atraso externo na próxima análise.",
        "Publicar roteiros curtos de primeiro atendimento para as categorias de maior volume "
        "e medir se o volume repetido cai no mês seguinte.",
    ]
    titulos = {insight["titulo"] for insight in insights}
    if "Backlog envelhecido" in titulos:
        recomendacoes.append(
            f"Zerar ou decidir todos os chamados abertos há mais de "
            f"{LIMIAR_BACKLOG_ANTIGO_DIAS} dias em um mutirão com prazo e dono por chamado."
        )
    if any(titulo.startswith("SLA fraco") for titulo in titulos):
        recomendacoes.append(
            "Implantar alertas em 50% e 80% do SLA para prioridades Crítica e Alta, "
            "com escalonamento automático ao vencer 80% sem resolução ou registro de andamento. A base não mede primeira resposta, portanto esse indicador precisa ser coletado antes de virar meta."
        )
    recomendacoes.append(
        "Repetir esta análise a cada fechamento de mês com a mesma base de cálculo, "
        "comparando taxa de resolução, SLA por prioridade e idade do backlog."
    )
    return recomendacoes


def _fmt(valor, sufixo: str = "") -> str:
    if valor is None:
        return "—"
    if isinstance(valor, float):
        texto = f"{valor:.2f}".rstrip("0").rstrip(".").replace(".", ",")
    else:
        texto = str(valor)
    return f"{texto}{sufixo}"


def _tabela_grupo(titulo: str, grupos: dict[str, dict]) -> list[str]:
    linhas = [
        f"### {titulo}",
        "",
        "| Grupo | Chamados | Resolvidos | Abertos | Taxa de resolução | Tempo médio (h) | SLA dos resolvidos | Satisfação |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for nome, dados in grupos.items():
        linhas.append(
            f"| {nome} | {dados['chamados']} | {dados['resolvidos']} | {dados['abertos']} "
            f"| {_fmt(dados['taxa_resolucao_pct'], '%')} "
            f"| {_fmt(dados['tempo_medio_resolucao_h'])} "
            f"| {_fmt(dados['sla_cumprido_pct'], '%')} "
            f"| {_fmt(dados['satisfacao_media'])} |"
        )
    linhas.append("")
    return linhas


def renderizar_markdown(kpis: dict, insights: list[dict], recomendacoes: list[str]) -> str:
    geral, backlog, periodo = kpis["geral"], kpis["backlog"], kpis["periodo"]
    linhas = [
        "# Relatório de Operação de Suporte — Bernardo da Costa Reis",
        "",
        "> Base **sintética** de estudo/portfólio, gerada para demonstrar método de análise. "
        "Não são dados reais de clientes nem de uma operação profissional.",
        "",
        f"Período da base: {periodo['inicio']} a {periodo['fim']} · "
        f"Data de referência do backlog/SLA operacional: {periodo['referencia_backlog']}"
        + (
            f" · **{periodo['ultimo_mes']} é mês parcial** (cobertura só até "
            f"{periodo['fim']}); não comparar o volume dele com meses fechados "
            "sem esse aviso."
            if periodo["ultimo_mes_parcial"]
            else ""
        ),
        "",
        "## KPIs principais",
        "",
        "| Indicador | Valor |",
        "|---|---:|",
        f"| Chamados analisados | {geral['total_chamados']} |",
        f"| Resolvidos | {geral['resolvidos']} ({_fmt(geral['taxa_resolucao_pct'], '%')}) |",
        f"| Abertos (backlog) | {geral['abertos']} |",
        f"| Tempo médio de resolução | {_fmt(geral['tempo_medio_resolucao_h'], ' h')} |",
        f"| Tempo mediano de resolução | {_fmt(geral['tempo_mediano_resolucao_h'], ' h')} |",
        f"| Tempo p90 de resolução | {_fmt(geral['tempo_p90_resolucao_h'], ' h')} |",
        f"| SLA dos resolvidos | {_fmt(geral['sla_cumprido_pct'], '%')} "
        f"({geral['resolvidos_dentro_do_sla']}/{geral['resolvidos']}) |",
        f"| SLA operacional (inclui abertos vencidos) | "
        f"{_fmt(geral['sla_operacional_pct'], '%')} "
        f"({geral['resolvidos_dentro_do_sla']}/{geral['denominador_sla_operacional']}) |",
        f"| Abertos já vencidos na referência | {geral['abertos_vencidos_sla']} |",
        f"| Abertos ainda dentro do prazo | {geral['abertos_dentro_do_prazo_sla']} |",
        f"| Resolvidos fora do SLA | {geral['resolvidos_fora_do_sla']} |",
        f"| Satisfação média | {_fmt(geral['satisfacao_media'], '/5')} |",
        f"| Notas 4 ou 5 | {_fmt(geral['satisfacao_notas_4_ou_5_pct'], '%')} |",
        f"| Idade média do backlog | {_fmt(backlog['idade_media_dias'], ' dias')} |",
        f"| Chamados abertos há mais de {LIMIAR_BACKLOG_ANTIGO_DIAS} dias | "
        f"{backlog[f'abertos_ha_mais_de_{LIMIAR_BACKLOG_ANTIGO_DIAS}_dias']} |",
        "",
        "## Insights acionáveis",
        "",
    ]
    for indice, insight in enumerate(insights, start=1):
        linhas += [
            f"### {indice}. {insight['titulo']}",
            "",
            f"- **Evidência:** {insight['evidencia']}",
            f"- **Ação sugerida:** {insight['acao']}",
            "",
        ]

    linhas += ["## Recomendações de operação", ""]
    linhas += [f"{i}. {texto}" for i, texto in enumerate(recomendacoes, start=1)]
    linhas += ["", "## Detalhamento", ""]
    linhas += _tabela_grupo("Por categoria", kpis["por_categoria"])
    linhas += _tabela_grupo("Por prioridade", kpis["por_prioridade"])
    linhas += _tabela_grupo("Por equipe", kpis["por_equipe"])
    linhas += _tabela_grupo("Por canal", kpis["por_canal"])
    linhas += _tabela_grupo("Por mês de abertura", kpis["por_mes"])
    linhas += [
        "## Método e limitações",
        "",
        "- KPIs calculados por `analise_suporte.py` (somente biblioteca padrão), "
        "com validação de colunas, datas, números e IDs duplicados.",
        "- Há dois SLAs: o **dos resolvidos** (dentro do prazo / resolvidos) e o "
        "**operacional** (dentro do prazo / resolvidos + abertos vencidos na "
        "referência). Aberto ainda dentro do prazo fica fora do denominador "
        "operacional, porque ainda pode cumprir o SLA. Reportar só o primeiro "
        "esconde a fila vencida.",
        "- A idade do backlog e o vencimento dos abertos usam a maior data de "
        "abertura da base como referência (ou `--referencia`), para o resultado "
        "ser reproduzível. Sem horário de abertura, a idade é contada em dias "
        "inteiros x 24h — aproximação conservadora.",
        "- O último mês da base pode ser parcial (cobertura termina antes do "
        "fim do mês); volume mensal só é comparável entre meses fechados ou "
        "com o aviso de parcialidade.",
        "- Dados sintéticos: os padrões servem para demonstrar o método; nenhuma "
        "conclusão aqui descreve uma empresa ou operação real.",
        "",
    ]
    return "\n".join(linhas)


def analisar(caminho_csv: Path, referencia: date | None = None) -> dict:
    chamados = carregar_chamados(caminho_csv)
    kpis = calcular_kpis(chamados, referencia=referencia)
    insights = gerar_insights(kpis)
    recomendacoes = gerar_recomendacoes(kpis, insights)
    return {"kpis": kpis, "insights": insights, "recomendacoes": recomendacoes}


def main(argv: list[str] | None = None) -> int:
    pasta_script = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(
        description="Analisa chamados de suporte e gera relatório Markdown + JSON."
    )
    parser.add_argument(
        "--csv",
        type=Path,
        default=pasta_script / "dados" / "base_chamados_suporte.csv",
        help="CSV de chamados (padrão: dados/base_chamados_suporte.csv ao lado do script)",
    )
    parser.add_argument(
        "--saida-dir",
        type=Path,
        default=pasta_script / "relatorios",
        help="pasta dos relatórios gerados (padrão: relatorios/ ao lado do script)",
    )
    parser.add_argument(
        "--referencia",
        type=date.fromisoformat,
        default=None,
        help="data de corte do backlog/SLA operacional no formato AAAA-MM-DD (padrão: maior abertura da base)",
    )
    args = parser.parse_args(argv)

    try:
        resultado = analisar(args.csv, referencia=args.referencia)
    except (ErroDeDados, FileNotFoundError) as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 1

    args.saida_dir.mkdir(parents=True, exist_ok=True)
    caminho_md = args.saida_dir / "relatorio-operacao-suporte.md"
    caminho_json = args.saida_dir / "relatorio-operacao-suporte.json"
    caminho_md.write_text(
        renderizar_markdown(resultado["kpis"], resultado["insights"], resultado["recomendacoes"]),
        encoding="utf-8",
    )
    caminho_json.write_text(
        json.dumps(resultado, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    geral = resultado["kpis"]["geral"]
    print(
        f"{geral['total_chamados']} chamados · {geral['resolvidos']} resolvidos "
        f"({geral['taxa_resolucao_pct']}%) · SLA resolvidos {geral['sla_cumprido_pct']}% · "
        f"SLA operacional {geral['sla_operacional_pct']}% · "
        f"satisfação {geral['satisfacao_media']}/5"
    )
    print(f"Relatório Markdown: {caminho_md}")
    print(f"Relatório JSON:     {caminho_json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
