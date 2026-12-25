#!/usr/bin/env python3
"""Limpeza/validação de CSV de chamados — Bernardo da Costa Reis.

Demonstra a etapa que vem ANTES da análise: a base real raramente
chega limpa. Este script, só com biblioteca padrão:

- normaliza cabeçalhos (espaços/caixa) e valores (espaços extras,
  caixa alta/baixa, acentos omitidos em campos de domínio);
- aceita datas ISO (AAAA-MM-DD), DD/MM/AAAA e DD-MM-AAAA, sempre
  emitindo ISO;
- aceita números com vírgula decimal ("6,5" -> 6.5);
- rejeita, com linha e motivo, o que não dá para corrigir sem
  inventar dado: ticket duplicado/vazio, data inválida, campo
  obrigatório vazio, número inválido ou não finito (NaN/inf/-inf),
  duração fora da faixa operacional de até 8760h, valor fora do domínio,
  satisfação fora de 1-5 e `sla_cumprido` incoerente com
  status/tempo/SLA.

Nada é corrigido "no chute": registro rejeitado vai para o relatório
de rejeitados com o conteúdo original, para a origem corrigir.

Uso:
    python3 limpar_chamados.py
    python3 limpar_chamados.py --entrada sujo.csv --saida limpo.csv \
        --rejeitados rejeitados.csv
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import re
import sys
import unicodedata
from datetime import date, datetime
from pathlib import Path

COLUNAS = [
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

# Domínios conhecidos da operação de estudo. Valor fora daqui é
# rejeitado (não "adivinhado"), para erro de digitação não virar
# categoria nova silenciosa no dashboard.
DOMINIOS = {
    "categoria": [
        "Acesso e senha", "Sistema lento", "Rede/Wi-Fi", "PDV/Caixa",
        "E-mail", "Hardware", "Software", "Impressora",
    ],
    "canal": ["Portal", "Telefone", "E-mail", "Presencial"],
    "prioridade": ["Crítica", "Alta", "Média", "Baixa"],
    "status": ["Resolvido", "Em atendimento", "Aguardando usuário", "Escalado"],
    "equipe": ["N1", "N2", "Infraestrutura", "Sistemas"],
    "sla_cumprido": ["Sim", "Não", "Em aberto"],
}

FORMATOS_DATA = ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y")

# Mesma faixa operacional do analisador: durações de suporte de até
# um ano (8760h). Valor finito acima disso é tratado como erro de
# origem/unidade e rejeitado para revisão, não aceito no KPI.
TEMPO_RESOLUCAO_MAX_H = 8760.0
SLA_MAX_H = 8760.0


def _chave(valor: str) -> str:
    """Chave de comparação: sem espaços extras, caixa ou acentos."""
    texto = " ".join((valor or "").split()).casefold()
    texto = unicodedata.normalize("NFKD", texto)
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", "", texto)


_MAPAS = {
    campo: {_chave(opcao): opcao for opcao in opcoes}
    for campo, opcoes in DOMINIOS.items()
}


def _canonico(campo: str, valor: str) -> str | None:
    return _MAPAS[campo].get(_chave(valor))


def _data(valor: str) -> date | None:
    valor = (valor or "").strip()
    for formato in FORMATOS_DATA:
        try:
            return datetime.strptime(valor, formato).date()
        except ValueError:
            continue
    return None


def _numero(valor: str) -> float | None:
    valor = (valor or "").strip().replace(" ", "")
    if not valor:
        return None
    try:
        numero = float(valor.replace(",", "."))
    except ValueError:
        return None
    # float() aceita NaN/inf/-inf, mas eles não são medidas válidas e
    # quebrariam comparações/formatação depois. Tratar como inválido
    # faz a linha ser rejeitada com motivo, sem derrubar a limpeza.
    return numero if math.isfinite(numero) else None


def _fmt_numero(valor: float) -> str:
    return str(int(valor)) if valor == int(valor) else str(valor)


def limpar_linhas(linhas: list[tuple[int, dict]]) -> tuple[list[dict], list[dict]]:
    """Recebe (número_da_linha, registro_bruto) e separa limpos/rejeitados."""
    limpos: list[dict] = []
    rejeitados: list[dict] = []
    ids_vistos: dict[str, int] = {}

    for numero_linha, bruto in linhas:
        # Normaliza cabeçalhos: " Ticket_ID " -> "ticket_id".
        registro = {
            (campo or "").strip().casefold(): (valor or "")
            for campo, valor in bruto.items()
            if campo is not None
        }
        motivos: list[str] = []

        ticket_id = " ".join(registro.get("ticket_id", "").split()).upper()
        if not ticket_id:
            motivos.append("ticket_id vazio")
        elif ticket_id in ids_vistos:
            motivos.append(
                f"ticket_id duplicado (primeira ocorrência na linha {ids_vistos[ticket_id]})"
            )

        abertura = _data(registro.get("data_abertura", ""))
        if abertura is None:
            motivos.append(
                f"data_abertura inválida ou vazia: {registro.get('data_abertura', '')!r}"
            )

        canonicos: dict[str, str] = {}
        for campo in ("categoria", "canal", "prioridade", "status", "equipe"):
            bruto_campo = registro.get(campo, "")
            if not bruto_campo.strip():
                motivos.append(f"{campo} vazio")
                continue
            canonico = _canonico(campo, bruto_campo)
            if canonico is None:
                motivos.append(f"{campo} fora do domínio conhecido: {bruto_campo.strip()!r}")
            else:
                canonicos[campo] = canonico

        sla_h = _numero(registro.get("sla_h", ""))
        if sla_h is None or not 0 < sla_h <= SLA_MAX_H:
            motivos.append(
                f"sla_h inválido/vazio ou fora da faixa operacional "
                f"(> 0 e <= {SLA_MAX_H:g}h): {registro.get('sla_h', '')!r}"
            )

        tempo_bruto = registro.get("tempo_resolucao_h", "").strip()
        tempo = _numero(tempo_bruto) if tempo_bruto else None
        if tempo_bruto and (
            tempo is None or not 0 <= tempo <= TEMPO_RESOLUCAO_MAX_H
        ):
            motivos.append(
                f"tempo_resolucao_h inválido ou fora da faixa operacional "
                f"(0 a {TEMPO_RESOLUCAO_MAX_H:g}h): {tempo_bruto!r}"
            )

        satisfacao_bruta = registro.get("satisfacao", "").strip()
        satisfacao = _numero(satisfacao_bruta) if satisfacao_bruta else None
        if satisfacao_bruta and (
            satisfacao is None
            or satisfacao != int(satisfacao)
            or not 1 <= satisfacao <= 5
        ):
            motivos.append(f"satisfacao fora de 1-5 ou inválida: {satisfacao_bruta!r}")

        sla_bruto = registro.get("sla_cumprido", "").strip()
        sla_cumprido = _canonico("sla_cumprido", sla_bruto) if sla_bruto else None
        if sla_bruto and sla_cumprido is None:
            motivos.append(f"sla_cumprido fora do domínio conhecido: {sla_bruto!r}")

        status = canonicos.get("status")
        if status == "Resolvido":
            if tempo is None and not tempo_bruto:
                motivos.append("chamado resolvido sem tempo_resolucao_h")
            esperado = None
            if (
                tempo is not None
                and 0 <= tempo <= TEMPO_RESOLUCAO_MAX_H
                and sla_h is not None
                and 0 < sla_h <= SLA_MAX_H
            ):
                esperado = "Sim" if tempo <= sla_h else "Não"
            if sla_cumprido is None and esperado is not None:
                sla_cumprido = esperado  # derivável sem inventar dado
            elif esperado is not None and sla_cumprido != esperado:
                motivos.append(
                    f"sla_cumprido incoerente: tempo {tempo}h x SLA {sla_h}h "
                    f"implica {esperado!r}, veio {sla_cumprido!r}"
                )
        elif status is not None:  # aberto
            if tempo_bruto or satisfacao_bruta:
                motivos.append(
                    "chamado aberto com tempo_resolucao_h/satisfacao preenchidos"
                )
            if sla_cumprido is None and not sla_bruto:
                sla_cumprido = "Em aberto"
            elif sla_cumprido not in (None, "Em aberto"):
                motivos.append(
                    f"chamado aberto com sla_cumprido {sla_cumprido!r} (esperado 'Em aberto')"
                )

        if motivos:
            rejeitados.append(
                {
                    "linha": numero_linha,
                    "ticket_id": ticket_id,
                    "motivo": "; ".join(motivos),
                    "registro_original": json.dumps(
                        {c: registro.get(c, "") for c in COLUNAS},
                        ensure_ascii=False,
                    ),
                }
            )
            continue

        ids_vistos[ticket_id] = numero_linha
        limpos.append(
            {
                "ticket_id": ticket_id,
                "data_abertura": abertura.isoformat(),
                "categoria": canonicos["categoria"],
                "canal": canonicos["canal"],
                "prioridade": canonicos["prioridade"],
                "status": status,
                "equipe": canonicos["equipe"],
                "tempo_resolucao_h": _fmt_numero(tempo) if tempo is not None else "",
                "sla_h": _fmt_numero(sla_h),
                "sla_cumprido": sla_cumprido,
                "satisfacao": _fmt_numero(satisfacao) if satisfacao is not None else "",
            }
        )

    return limpos, rejeitados


def limpar_csv(entrada: Path, saida: Path, rejeitados_path: Path) -> tuple[int, int]:
    with entrada.open(encoding="utf-8-sig", newline="") as arquivo:
        leitor = csv.DictReader(arquivo)
        linhas = list(enumerate(leitor, start=2))

    limpos, rejeitados = limpar_linhas(linhas)

    saida.parent.mkdir(parents=True, exist_ok=True)
    with saida.open("w", encoding="utf-8", newline="") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=COLUNAS)
        escritor.writeheader()
        escritor.writerows(limpos)

    rejeitados_path.parent.mkdir(parents=True, exist_ok=True)
    with rejeitados_path.open("w", encoding="utf-8", newline="") as arquivo:
        escritor = csv.DictWriter(
            arquivo, fieldnames=["linha", "ticket_id", "motivo", "registro_original"]
        )
        escritor.writeheader()
        escritor.writerows(rejeitados)

    return len(limpos), len(rejeitados)


def main(argv: list[str] | None = None) -> int:
    pasta_script = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(
        description="Limpa/valida CSV de chamados e separa rejeitados com motivo."
    )
    parser.add_argument(
        "--entrada",
        type=Path,
        default=pasta_script / "dados" / "exemplo_chamados_sujo.csv",
        help="CSV bruto (padrão: dados/exemplo_chamados_sujo.csv)",
    )
    parser.add_argument(
        "--saida",
        type=Path,
        default=pasta_script / "dados" / "exemplo_chamados_limpo.csv",
        help="CSV limpo gerado (padrão: dados/exemplo_chamados_limpo.csv)",
    )
    parser.add_argument(
        "--rejeitados",
        type=Path,
        default=pasta_script / "relatorios" / "rejeitados_limpeza.csv",
        help="relatório de rejeitados (padrão: relatorios/rejeitados_limpeza.csv)",
    )
    args = parser.parse_args(argv)

    try:
        n_limpos, n_rejeitados = limpar_csv(args.entrada, args.saida, args.rejeitados)
    except FileNotFoundError as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 1

    print(f"{n_limpos} registros limpos -> {args.saida}")
    print(f"{n_rejeitados} registros rejeitados -> {args.rejeitados}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
