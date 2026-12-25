#!/usr/bin/env python3
"""Simulador transparente de triagem de chamados para suporte SaaS / Service Desk N1.

Projeto de estudo de Bernardo da Costa Reis. Usa apenas a biblioteca padrão
do Python e regras explícitas (sem machine learning e sem dados reais).

A saída é uma recomendação de triagem: categoria, prioridade, SLA sugerido,
fila responsável, necessidade de escalonamento e justificativas auditáveis.
Ela não substitui o julgamento do analista nem as políticas da empresa.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import unicodedata
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable


def normalizar(texto: str) -> str:
    """Remove acentos, baixa a caixa e compacta espaços para comparar termos."""
    texto = unicodedata.normalize("NFKD", texto or "")
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    texto = texto.lower()
    texto = re.sub(r"[^a-z0-9/ ]+", " ", texto)
    return re.sub(r"\s+", " ", texto).strip()


# Indisponibilidade geral de PDV/caixas: a operação de venda inteira parou.
# As variantes são geradas por combinação (equipamento × ação/estado) para
# cobrir formulações comuns do mesmo fato, sem decorar frases isoladas.
# Um caixa só fora do ar NÃO entra aqui: continua impacto individual.
_EQUIPAMENTOS_PDV_SINGULAR = ("caixa", "pdv", "ponto de venda", "terminal de caixa")
_EQUIPAMENTOS_PDV_PLURAL = (
    "caixas", "pdvs", "pontos de venda", "terminais de caixa",
)
FRASES_INDISPONIBILIDADE_GERAL_PDV = [
    *(
        f"nenhum {equipamento} consegue {acao}"
        for equipamento in _EQUIPAMENTOS_PDV_SINGULAR
        for acao in ("finalizar", "vender", "operar")
    ),
    *(
        f"todos os {equipamento} {auxiliar}{estado}"
        for equipamento in _EQUIPAMENTOS_PDV_PLURAL
        for auxiliar in ("", "estao ", "ficaram ", "continuam ", "seguem ", "permanecem ")
        for estado in (
            "fora do ar", "indisponiveis", "parados", "inoperantes",
            "sem funcionar", "nao funcionam", "nao vendem",
            "nao operacionais", "nao estao operacionais",
        )
    ),
    *(
        f"nenhum {equipamento} {auxiliar}{estado}"
        for equipamento in _EQUIPAMENTOS_PDV_SINGULAR
        for auxiliar in ("", "esta ")
        for estado in ("funcionando", "operacional", "disponivel")
    ),
    *(
        f"nenhum {equipamento} funciona"
        for equipamento in _EQUIPAMENTOS_PDV_SINGULAR
    ),
    *(
        f"{prefixo} nenhum {equipamento} {estado}"
        for prefixo in ("sem", "loja sem", "nao ha", "nao tem")
        for equipamento in _EQUIPAMENTOS_PDV_SINGULAR
        for estado in ("funcionando", "operacional", "disponivel")
    ),
    *(
        f"ninguem consegue {acao}"
        for acao in ("vender", "finalizar", "operar", "finalizar venda", "finalizar vendas")
    ),
]

# Ordem importa apenas como desempate: categorias operacionais específicas
# aparecem antes de categorias genéricas.
CATEGORIAS: dict[str, dict[str, object]] = {
    "PDV/Caixa": {
        "termos": [
            "pdv", "pdvs", "caixa", "caixas", "ponto de venda", "pontos de venda",
            "terminal de caixa", "terminais de caixa",
            "cupom fiscal", "nota fiscal", "leitor de codigo",
            "pin pad", "pinpad", "gaveta de dinheiro", "nao vende", "sem vender",
            "nao consigo vender", "nao consegue vender", "nao conseguem vender",
            "pdv indisponivel", "loja inteira",
            "fechamento de caixa", "sangria", "tef",
            *FRASES_INDISPONIBILIDADE_GERAL_PDV,
        ],
        "fila": "Suporte N1 — Operação/PDV",
        "runbook": "runbooks/06-pdv-caixa.md",
    },
    "API/Integração": {
        "termos": [
            "api", "integracao", "webhook", "endpoint", "http 400", "http 401",
            "http 403", "http 404", "http 409", "http 422", "http 500",
            "http 502", "http 503", "timeout na integracao", "payload",
            "json invalido", "token expirado", "sincronizacao",
        ],
        "fila": "Suporte N1 — Integrações",
        "runbook": "runbooks/03-erro-api-integracao.md",
    },
    "E-mail": {
        "termos": [
            "e mail", "email", "caixa de entrada", "caixa de e mail", "caixa de email",
            "nao recebe mensagens", "nao envia mensagens", "bounce", "spam",
            "outlook", "webmail", "mensagem devolvida", "cota da caixa",
        ],
        "fila": "Suporte N1 — E-mail",
        "runbook": "runbooks/07-email.md",
    },
    "Acesso e senha": {
        "termos": [
            "senha", "login", "logar", "acesso negado", "usuario bloqueado",
            "conta bloqueada", "autenticacao", "mfa", "dois fatores", "2fa",
            "permissao", "sem permissao", "esqueci minha senha", "redefinir senha",
            "acessar o sistema", "entrar no sistema", "nao consigo acessar",
            "nao consigo entrar", "usuario invalido",
        ],
        "fila": "Suporte N1 — Acesso",
        "runbook": "runbooks/01-login-senha.md",
    },
    "Impressora": {
        "termos": [
            "impressora", "imprimir", "impressao", "spooler", "fila de impressao",
            "etiqueta", "papel atolado", "toner", "scanner nao imprime",
        ],
        "fila": "Suporte N1 — Periféricos",
        "runbook": "runbooks/04-impressora.md",
    },
    "Rede/Wi-Fi": {
        "termos": [
            "wifi", "wi fi", "rede", "internet caiu", "sem internet", "dns",
            "vpn", "roteador", "switch", "cabo de rede", "ping", "latencia de rede",
            "nao conecta",
        ],
        "fila": "Suporte N1 — Rede",
        "runbook": "runbooks/05-rede-wifi.md",
    },
    "Sistema lento": {
        "termos": [
            "lento", "lentidao", "travando", "congelando", "demora para abrir",
            "carregando", "performance", "tela branca", "timeout", "muito devagar",
        ],
        "fila": "Suporte N1 — Aplicação",
        "runbook": "runbooks/02-sistema-lento.md",
    },
    "Software/Outros": {
        "termos": [],
        "fila": "Suporte N1 — Triagem geral",
        "runbook": "README.md",
    },
}

# Negação contextual: um termo só conta se a ocorrência não estiver sob
# negação imediatamente anterior na mesma cláusula. Ex.: "não houve
# vazamento", "não são todos os caixas" e "não estou parado" não disparam
# os sinais, mas "sem vender" e "não consegue vender" continuam contando,
# porque a negação faz parte da própria expressão do problema.
NEGADORES = {"nao", "nunca", "jamais", "nem", "nenhum", "nenhuma", "ninguem", "sem"}
FRONTEIRAS_DE_CLAUSULA = {"|", "mas", "porem", "entretanto", "contudo", "todavia"}
# Palavras que podem ficar entre o negador e o termo sem quebrar o escopo
# em construções mais longas ("não se trata de um vazamento"). Inclui os
# substantivos-ponte de relatos de ausência de evidência: "sem qualquer
# indício de fraude", "sem evidência/suspeita/registro de vazamento" negam
# o termo de segurança, não o afirmam. Palavras de conteúdo fora desta
# lista (ex.: "dúvida" em "sem dúvida houve fraude") quebram o escopo.
PONTE_DE_NEGACAO = {
    # ligação, artigos, preposições e determinantes
    "e", "sao", "foi", "foram", "houve", "ha", "havia", "estou", "esta", "estao",
    "era", "se", "trata", "que", "de", "do", "da", "dos", "das",
    # verbos de existência/constatação comuns em "não existe/há relato de..."
    "existe", "existem", "consta", "constam", "aparece", "aparecem",
    "surgiu", "surgiram",
    "um", "uma", "nenhum", "nenhuma", "qualquer", "algum", "alguma",
    "alguns", "algumas", "outro", "outra", "outros", "outras", "tipo",
    "forma", "realmente",
    # substantivos-ponte (ausência de evidência do fato)
    "sinal", "sinais", "evidencia", "evidencias", "indicio", "indicios",
    "suspeita", "suspeitas", "registro", "registros", "vestigio",
    "vestigios", "prova", "provas", "relato", "relatos", "confirmacao",
    "ocorrencia", "ocorrencias",
    # qualificadores/particípios comuns dessas construções
    "aparente", "aparentes", "concreto", "concreta", "concretos", "concretas",
    "claro", "clara", "recente", "recentes", "consistente", "consistentes",
    "material", "materiais", "suficiente", "suficientes", "formal", "formais",
    "objetivo", "objetiva", "robusto", "robusta", "confiavel", "confiaveis",
    "verificavel", "verificaveis",
    "real", "reais", "encontrado", "encontrada", "identificado",
    "identificada", "detectado", "detectada", "confirmado", "confirmada",
    "relatado", "relatada", "localizado", "localizada", "constatado",
    "constatada", "observado", "observada", "verificado", "verificada",
    "comprovado", "comprovada", "documentado", "documentada",
    "registrado", "registrada",
}

SINAIS_SEGURANCA = [
    "vazamento", "invasao", "ransomware", "fraude", "comprometimento", "ataque",
    "dados expostos", "dados de clientes expostos", "phishing",
    "e mail suspeito", "link suspeito", "link falso", "boleto falso",
]

# Impacto: quantas pessoas/operações foram atingidas.
IMPACTO_TERMOS: dict[int, list[str]] = {
    3: [
        "todos", "toda a loja", "toda a empresa", "operacao parada",
        "ninguem consegue", "todos os caixas", "sistema fora do ar",
        "indisponivel para todos", "filial inteira", "sem vender",
        "ninguem na empresa", "loja inteira", "pdv indisponivel",
        *FRASES_INDISPONIBILIDADE_GERAL_PDV,
    ],
    2: [
        "equipe", "setor", "alguns usuarios", "varios usuarios", "loja",
        "departamento", "grupo", "dois caixas", "tres caixas",
    ],
    1: [
        "somente eu", "so eu", "meu usuario", "minha maquina", "um usuario",
        "apenas um", "meu computador", "um caixa", "uma estacao",
    ],
}

# Urgência: existe prazo ou bloqueio imediato?
URGENCIA_TERMOS: dict[int, list[str]] = {
    3: [
        "urgente", "agora", "imediatamente", "cliente esperando",
        "fila no caixa", "nao consigo trabalhar", "parado", "parados", "critico",
        "prazo vencendo hoje", "fechamento hoje", "nao consigo vender",
        "nao consegue vender", "nao conseguem vender", "pdv indisponivel",
        "sistema caiu",
        *FRASES_INDISPONIBILIDADE_GERAL_PDV,
    ],
    2: [
        "hoje", "atrapalhando", "bloqueia meu trabalho", "preciso finalizar",
        "ainda consigo trabalhar com dificuldade",
    ],
    1: [
        "sem pressa", "quando possivel", "duvida", "melhoria", "sugestao",
        "consigo trabalhar normalmente",
    ],
}

SINAIS_ESCALONAMENTO = [
    "vazamento de dados", "dados de clientes expostos", "suspeita de invasao",
    "ransomware", "fraude", "cobranca duplicada", "pagamento duplicado",
    "perda de dados", "banco de dados corrompido", "todos os caixas",
    "operacao parada", "sistema fora do ar", "erro 500 para todos",
    "loja inteira", "pdv indisponivel",
    *FRASES_INDISPONIBILIDADE_GERAL_PDV,
]

# Política de manutenção: indisponibilidade geral conhecida durante janela
# programada/autorizada em andamento não vira crise automática (máximo P3,
# sem escalonamento automático), desde que não haja impacto inesperado.
# Se a manutenção terminou/atrasou, os PDVs continuam indisponíveis ou
# ninguém consegue vender, a exceção cai e volta a regra normal (P1/escalar).
FRASES_MANUTENCAO_AUTORIZADA_EM_ANDAMENTO = [
    "manutencao programada autorizada em andamento",
    "manutencao planejada autorizada em andamento",
    "manutencao autorizada em andamento",
    "janela de manutencao autorizada em andamento",
    "janela de manutencao programada autorizada em andamento",
]
FRASES_IMPACTO_INESPERADO_MANUTENCAO = [
    "manutencao terminou", "manutencao acabou", "manutencao atrasou",
    "mas atrasou", "mas terminou", "mas acabou",
    "atraso na manutencao", "manutencao atrasada", "apos a manutencao",
    "depois da manutencao", "continuam indisponiveis", "continua indisponivel",
    "continuam fora do ar", "continua fora do ar", "seguem indisponiveis",
    "permanecem indisponiveis", "ninguem consegue vender",
    "ninguem consegue finalizar", "nao consegue vender", "nao conseguem vender",
    "sem vender", "impacto inesperado", "fora do previsto",
    "alem do previsto", "cliente esperando", "fila no caixa",
]

# SLA ilustrativo: primeira resposta / solução-alvo. Solução-alvo alinhada à base
# do dashboard (Crítica 4h, Alta 8h, Média 24h, Baixa/P4 48h).
SLA_POR_PRIORIDADE: dict[str, dict[str, object]] = {
    "P1 — Crítica": {"primeira_resposta_h": 0.5, "solucao_alvo_h": 4},
    "P2 — Alta": {"primeira_resposta_h": 2, "solucao_alvo_h": 8},
    "P3 — Média": {"primeira_resposta_h": 8, "solucao_alvo_h": 24},
    "P4 — Baixa": {"primeira_resposta_h": 24, "solucao_alvo_h": 48},
}


@dataclass(frozen=True)
class Chamado:
    id: str
    titulo: str
    descricao: str
    solicitante: str = ""
    canal: str = ""


@dataclass(frozen=True)
class ResultadoTriagem:
    id: str
    categoria: str
    prioridade: str
    impacto: int
    urgencia: int
    primeira_resposta_h: float
    solucao_alvo_h: int
    fila_sugerida: str
    runbook: str
    escalar: bool
    destino_escalonamento: str
    justificativas: list[str]
    proximos_passos: list[str]


def _tokens_com_fronteiras(texto: str) -> list[str]:
    """Normaliza mantendo pontuação de cláusula como token "|" de fronteira."""
    sem_acentos = unicodedata.normalize("NFKD", texto or "")
    sem_acentos = "".join(c for c in sem_acentos if not unicodedata.combining(c))
    minusculas = sem_acentos.lower()
    com_fronteiras = re.sub(r"[.,;:!?]+", " | ", minusculas)
    limpo = re.sub(r"[^a-z0-9| ]+", " ", com_fronteiras)
    return limpo.split()


def _ocorrencia_negada(tokens: list[str], inicio: int) -> bool:
    """Diz se a ocorrência que começa em `inicio` está sob negação anterior.

    Procura um negador até 4 tokens antes (ou até 6 se só houver palavras
    de ligação no meio), sem atravessar fronteira de cláusula, conjunção
    de contraste ou o "e" que abre outra oração. A negação interna da
    própria expressão ("sem vender", "não consegue vender") não entra
    aqui, porque a busca olha apenas os tokens anteriores à ocorrência.
    """
    for posicao in range(inicio - 1, max(-1, inicio - 7), -1):
        token = tokens[posicao]
        if token in FRONTEIRAS_DE_CLAUSULA:
            return False
        if token == "e":
            # "e" logo após o negador é o verbo ser ("não é urgente");
            # nos demais casos, abre outra oração e encerra o escopo.
            if posicao == 0 or tokens[posicao - 1] not in NEGADORES:
                return False
            continue
        if token not in NEGADORES:
            continue
        intervenientes = tokens[posicao + 1 : inicio]
        # "não só/apenas X" é construção de foco, não negação de X.
        foco = intervenientes[1:] if intervenientes[:1] == ["e"] else intervenientes
        if foco and foco[0] in {"so", "apenas", "somente"}:
            return False
        if token == "sem":
            # "sem" nega de perto e só através de palavras-ponte:
            # "sem vazamento", "sem qualquer indício de fraude",
            # "sem qualquer tipo de evidência de fraude". Qualquer palavra
            # de conteúdo no meio ("sem dúvida houve fraude") quebra o escopo.
            return len(intervenientes) <= 5 and all(
                t in PONTE_DE_NEGACAO for t in intervenientes
            )
        if len(intervenientes) <= 3:
            return True
        return len(intervenientes) <= 5 and all(
            t in PONTE_DE_NEGACAO for t in intervenientes
        )
    return False


def _termos_encontrados(texto: str, termos: Iterable[str]) -> list[str]:
    # Só palavra/expressão inteira: "rede" não pode casar com "redefinir".
    # Ocorrências sob negação contextual não contam; se o mesmo termo
    # aparecer de novo afirmado, a ocorrência afirmativa conta.
    tokens = _tokens_com_fronteiras(texto)
    encontrados: list[str] = []
    for termo in termos:
        tokens_termo = normalizar(termo).split()
        tamanho = len(tokens_termo)
        for inicio in range(len(tokens) - tamanho + 1):
            if tokens[inicio : inicio + tamanho] != tokens_termo:
                continue
            if not _ocorrencia_negada(tokens, inicio):
                encontrados.append(termo)
                break
    return encontrados


def classificar_categoria(texto: str) -> tuple[str, list[str]]:
    """Classifica pela maior quantidade de termos; desempata pela ordem do mapa."""
    melhor_categoria = "Software/Outros"
    melhores_termos: list[str] = []

    for categoria, config in CATEGORIAS.items():
        termos = _termos_encontrados(texto, config["termos"])  # type: ignore[arg-type]
        if len(termos) > len(melhores_termos):
            melhor_categoria = categoria
            melhores_termos = termos

    return melhor_categoria, melhores_termos


def pontuar_dimensao(texto: str, mapa: dict[int, list[str]], padrao: int = 1) -> tuple[int, list[str]]:
    """Retorna a maior pontuação encontrada e os termos que a sustentam."""
    for pontos in sorted(mapa, reverse=True):
        termos = _termos_encontrados(texto, mapa[pontos])
        if termos:
            return pontos, termos
    return padrao, []


def definir_prioridade(impacto: int, urgencia: int) -> str:
    """Matriz impacto × urgência, cada dimensão de 1 a 3."""
    if not (1 <= impacto <= 3 and 1 <= urgencia <= 3):
        raise ValueError("impacto e urgência devem estar entre 1 e 3")

    matriz = {
        (3, 3): "P1 — Crítica",
        (3, 2): "P1 — Crítica",
        (2, 3): "P2 — Alta",
        (3, 1): "P2 — Alta",
        (2, 2): "P3 — Média",
        (1, 3): "P2 — Alta",
        (2, 1): "P3 — Média",
        (1, 2): "P3 — Média",
        (1, 1): "P4 — Baixa",
    }
    return matriz[(impacto, urgencia)]


def _destino_escalonamento(categoria: str, texto: str) -> str:
    if _termos_encontrados(texto, SINAIS_SEGURANCA):
        return "Segurança da Informação + N2 (imediato)"
    if categoria == "API/Integração":
        return "N2 — Integrações/Engenharia"
    if categoria == "Rede/Wi-Fi":
        return "N2 — Infraestrutura/Rede"
    if categoria == "PDV/Caixa":
        return "N2 — Operação/PDV + responsável da loja"
    return "N2 — Aplicação"


def triar(chamado: Chamado) -> ResultadoTriagem:
    texto = f"{chamado.titulo}. {chamado.descricao}"

    categoria, termos_categoria = classificar_categoria(texto)
    impacto, termos_impacto = pontuar_dimensao(texto, IMPACTO_TERMOS, padrao=1)
    urgencia, termos_urgencia = pontuar_dimensao(texto, URGENCIA_TERMOS, padrao=1)
    prioridade = definir_prioridade(impacto, urgencia)
    seguranca = _termos_encontrados(texto, SINAIS_SEGURANCA)
    if seguranca and not prioridade.startswith("P1"):
        prioridade = "P2 — Alta"  # risco de segurança nunca fica abaixo de P2

    sinais = _termos_encontrados(texto, SINAIS_ESCALONAMENTO)
    sinais += [t for t in seguranca if t not in sinais]

    indisponibilidade_geral = _termos_encontrados(
        texto, FRASES_INDISPONIBILIDADE_GERAL_PDV
    )
    manutencao_autorizada = _termos_encontrados(
        texto, FRASES_MANUTENCAO_AUTORIZADA_EM_ANDAMENTO
    )
    impacto_inesperado = _termos_encontrados(
        texto, FRASES_IMPACTO_INESPERADO_MANUTENCAO
    )
    sinais_conhecidos_pdv = set(FRASES_INDISPONIBILIDADE_GERAL_PDV) | {
        "todos os caixas", "operacao parada", "sistema fora do ar",
        "loja inteira", "pdv indisponivel",
    }
    sinais_alem_da_manutencao = [
        sinal for sinal in sinais if sinal not in sinais_conhecidos_pdv
    ]
    manutencao_planejada = bool(
        indisponibilidade_geral
        and manutencao_autorizada
        and not impacto_inesperado
        and not seguranca
        and not sinais_alem_da_manutencao
    )
    if manutencao_planejada:
        # Janela conhecida e autorizada: acompanhar sem tratar como crise.
        prioridade = "P3 — Média"
    sla = SLA_POR_PRIORIDADE[prioridade]

    escalar = (prioridade == "P1 — Crítica" or bool(sinais)) and not manutencao_planejada
    destino = _destino_escalonamento(categoria, texto) if escalar else "Não escalar nesta etapa"

    justificativas: list[str] = []
    if termos_categoria:
        justificativas.append(
            f"Categoria {categoria}: termos encontrados: {', '.join(termos_categoria)}."
        )
    else:
        justificativas.append(
            "Categoria Software/Outros: nenhum termo conhecido foi encontrado; confirmar manualmente."
        )

    if termos_impacto:
        justificativas.append(f"Impacto {impacto}/3: {', '.join(termos_impacto)}.")
    else:
        justificativas.append("Impacto 1/3 por padrão: alcance não informado; perguntar quantos usuários foram afetados.")

    if termos_urgencia:
        justificativas.append(f"Urgência {urgencia}/3: {', '.join(termos_urgencia)}.")
    else:
        justificativas.append("Urgência 1/3 por padrão: prazo/bloqueio não informado; confirmar com o solicitante.")

    justificativas.append(
        f"Prioridade {prioridade} (matriz impacto {impacto} × urgência {urgencia}"
        + ("; mínimo P2 por risco de segurança)." if seguranca else ").")
    )
    if manutencao_planejada:
        justificativas.append(
            "Política de manutenção: indisponibilidade geral conhecida durante "
            f"{', '.join(manutencao_autorizada)}, sem impacto inesperado informado; "
            "prioridade limitada a P3 e sem escalonamento automático. "
            "Reclassificar para P1 e escalar se a manutenção terminar/atrasar, "
            "os PDVs continuarem indisponíveis ou ninguém conseguir vender."
        )
    elif sinais:
        justificativas.append(f"Sinal de escalonamento: {', '.join(sinais)}.")
    elif escalar:
        justificativas.append("Escalonamento recomendado porque a prioridade calculada é P1.")
    else:
        justificativas.append("Sem sinal imediato de escalonamento; seguir o runbook no N1 e reavaliar.")

    config = CATEGORIAS[categoria]
    proximos_passos = [
        "Confirmar impacto, urgência e se existe alternativa temporária (workaround).",
        f"Seguir o runbook indicado: {config['runbook']}.",
        "Registrar horário, usuário/estação afetados, mensagem de erro literal e evidências sem dados sensíveis.",
    ]
    if manutencao_planejada:
        proximos_passos.append(
            "Confirmar responsável e horário previsto de término da manutenção, "
            "monitorar a janela e reclassificar/escalar se houver atraso ou impacto inesperado."
        )
    elif escalar:
        proximos_passos.append(f"Escalonar para {destino} com resumo, evidências e o que já foi testado.")
    else:
        proximos_passos.append("Se o runbook não resolver ou o impacto crescer, reclassificar e escalar com as evidências.")

    return ResultadoTriagem(
        id=chamado.id,
        categoria=categoria,
        prioridade=prioridade,
        impacto=impacto,
        urgencia=urgencia,
        primeira_resposta_h=float(sla["primeira_resposta_h"]),
        solucao_alvo_h=int(sla["solucao_alvo_h"]),
        fila_sugerida=str(config["fila"]),
        runbook=str(config["runbook"]),
        escalar=escalar,
        destino_escalonamento=destino,
        justificativas=justificativas,
        proximos_passos=proximos_passos,
    )


def ler_chamados_csv(caminho: Path) -> list[Chamado]:
    with caminho.open("r", encoding="utf-8-sig", newline="") as arquivo:
        leitor = csv.DictReader(arquivo)
        obrigatorias = {"id", "titulo", "descricao"}
        if leitor.fieldnames is None or not obrigatorias.issubset(set(leitor.fieldnames)):
            raise ValueError(
                "CSV precisa das colunas id,titulo,descricao "
                "(solicitante e canal são opcionais)."
            )
        return [
            Chamado(
                id=(linha.get("id") or "").strip(),
                titulo=(linha.get("titulo") or "").strip(),
                descricao=(linha.get("descricao") or "").strip(),
                solicitante=(linha.get("solicitante") or "").strip(),
                canal=(linha.get("canal") or "").strip(),
            )
            for linha in leitor
            if any((valor or "").strip() for valor in linha.values())
        ]


def imprimir_resultados(resultados: list[ResultadoTriagem]) -> None:
    for resultado in resultados:
        print(f"\n[{resultado.id}] {resultado.categoria} | {resultado.prioridade}")
        print(
            f"  Impacto {resultado.impacto}/3 · Urgência {resultado.urgencia}/3 · "
            f"1ª resposta {resultado.primeira_resposta_h:g}h · solução-alvo {resultado.solucao_alvo_h}h"
        )
        print(f"  Fila: {resultado.fila_sugerida}")
        print(f"  Runbook: {resultado.runbook}")
        print(
            "  Escalar: "
            + (f"sim → {resultado.destino_escalonamento}" if resultado.escalar else "não nesta etapa")
        )
        for justificativa in resultado.justificativas:
            print(f"  - {justificativa}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Triagem transparente de chamados sintéticos de suporte SaaS/N1."
    )
    parser.add_argument(
        "csv",
        nargs="?",
        default=str(Path(__file__).with_name("exemplos_chamados_sinteticos.csv")),
        help="CSV com id,titulo,descricao (padrão: exemplos sintéticos do projeto)",
    )
    parser.add_argument("--json", action="store_true", help="emite JSON em vez de texto")
    args = parser.parse_args(argv)

    try:
        chamados = ler_chamados_csv(Path(args.csv))
    except (OSError, ValueError) as erro:
        print(f"Erro ao ler chamados: {erro}", file=sys.stderr)
        return 2

    resultados = [triar(chamado) for chamado in chamados]
    if args.json:
        print(json.dumps([asdict(r) for r in resultados], ensure_ascii=False, indent=2))
    else:
        print("SIMULADOR DE TRIAGEM — dados sintéticos, regras transparentes")
        imprimir_resultados(resultados)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
