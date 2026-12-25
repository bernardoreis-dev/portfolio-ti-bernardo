# Dashboard de Suporte V2 — análise em Python

**Bernardo da Costa Reis** · projeto prático de portfólio (suporte técnico / dados / QA júnior)

Evolução do dashboard em Excel + SQL: aqui a mesma base de chamados é analisada por um
script Python executável que **valida os dados, calcula KPIs e gera um relatório com
insights acionáveis e recomendações de operação** — em vez de só mostrar números.

> **Honestidade sobre os dados:** a base é **sintética** (240 chamados inventados para
> estudo). O projeto demonstra método, ferramentas em retomada prática e raciocínio de
> operação de suporte. Não é experiência profissional nem descreve uma empresa real.

## Como rodar

Pré-requisito: Python 3.10 ou mais novo. **Nenhuma biblioteca externa** — só biblioteca padrão.

```bash
cd v2-dashboard-suporte

# Gera relatorios/relatorio-operacao-suporte.md e .json a partir da base incluída
python3 analise_suporte.py

# Limpa a amostra suja: gera dados/exemplo_chamados_limpo.csv e
# relatorios/rejeitados_limpeza.csv (5 limpos, 9 rejeitados com motivo)
python3 limpar_chamados.py

# Testes automatizados (38 testes: análise + limpeza, valores calculados à mão)
python3 -m unittest discover -s tests -v
```

Opções úteis:

```bash
# Analisar outro CSV com as mesmas colunas
python3 analise_suporte.py --csv caminho/para/chamados.csv

# Fixar a data de corte do backlog (padrão: maior data de abertura da base)
python3 analise_suporte.py --referencia 2026-12-31

# Escolher a pasta de saída
python3 analise_suporte.py --saida-dir relatorios
```

Saída esperada com a base incluída:

```text
240 chamados · 180 resolvidos (75.0%) · SLA resolvidos 82.2% · SLA operacional 61.7% · satisfação 4.35/5
```

## O que o script faz

1. **Valida a entrada** — colunas obrigatórias, datas ISO, números finitos
   (NaN/inf/-inf são rejeitados), faixa operacional de duração
   (`tempo_resolucao_h` de 0 a 8760h e `sla_h` maior que 0 até 8760h;
   8760h = 1 ano), `satisfacao` inteira de 1 a 5 ou vazia, `ticket_id`
   vazio ou duplicado. Valor finito extremo acima do teto, como `1e308`,
   é rejeitado na carga com linha e campo, antes de qualquer média/KPI.
   Erro aponta a linha exata do CSV.
2. **Calcula KPIs** — volume, taxa de resolução, tempo médio/mediano/p90 de resolução,
   os dois SLAs (resolvidos e operacional, ver Método), satisfação média e % de notas 4–5,
   idade do backlog e abertos vencidos/antigos.
3. **Quebra por categoria, prioridade, equipe, canal e mês** — cada grupo com volume,
   resolvidos, abertos, taxa de resolução, tempo médio, SLA e satisfação.
4. **Confere a qualidade do dado** — verifica se o campo `sla_cumprido` bate com a
   regra `tempo_resolucao_h <= sla_h` antes de confiar no indicador.
5. **Gera insights com evidência e ação** — regras com limiares explícitos no código
   (ex.: SLA abaixo de 80% em prioridade Crítica/Alta vira alerta; categoria só entra
   no ranking de pior SLA com pelo menos 10 resolvidos, para não concluir de amostra pequena).
6. **Escreve o relatório em Markdown** (para ler/compartilhar) **e JSON** (para outra
   ferramenta consumir os mesmos números).
7. **Limpa CSV sujo antes da análise** (`limpar_chamados.py`) — normaliza cabeçalhos,
   espaços, caixa/acentos em campos de domínio, datas em formatos comuns e números com
   vírgula decimal; o que não dá para corrigir sem inventar dado (duplicado, data inválida,
   campo vazio, número não finito, duração fora da faixa operacional de 8760h,
   fora de domínio, SLA incoerente) vai para o relatório de rejeitados com
   linha e motivo. Exemplo incluído: 14 registros sujos -> 5 limpos + 9 rejeitados.

## Achados na base de estudo

Exemplos do que o relatório aponta automaticamente nesta base sintética:

- **SLA dos resolvidos de 82,2% (148/180) esconde a fila**: os 60 abertos já estavam
  vencidos em 23/12/2026, então o SLA operacional é **61,7% (148/240)**.
- Prioridade **Crítica** com SLA de apenas 66,7% e **Alta** com 72,5% — o prazo falha
  justamente onde o impacto é maior.
- **Acesso e senha** e **Rede/Wi-Fi** entre os piores cumprimentos de SLA (~70%),
  candidatas a base de conhecimento, autoatendimento e roteiro de primeiro atendimento.
- Backlog envelhecido: maioria dos 60 abertos há mais de 30 dias na data de referência.
- Satisfação menor fora do SLA (4,19) do que dentro (4,39): atraso custa percepção,
  e aviso proativo ao usuário entra como recomendação.

## Estrutura

```text
v2-dashboard-suporte/
├── analise_suporte.py          # analisador + CLI (biblioteca padrão)
├── limpar_chamados.py          # limpeza/validação de CSV sujo + rejeitados
├── dados/
│   ├── base_chamados_suporte.csv   # base sintética (cópia da V1, para rodar isolado)
│   ├── exemplo_chamados_sujo.csv   # amostra suja de propósito (14 registros)
│   └── exemplo_chamados_limpo.csv  # saída limpa gerada (5 registros)
├── relatorios/
│   ├── relatorio-operacao-suporte.md    # relatório gerado
│   ├── relatorio-operacao-suporte.json  # mesmos dados, estruturados
│   └── rejeitados_limpeza.csv           # 9 rejeitados com linha e motivo
└── tests/
    ├── test_analise_suporte.py  # testes da análise
    └── test_limpar_chamados.py  # testes da limpeza
```

## Método

- Há **dois SLAs**: o **dos resolvidos** (dentro do prazo / resolvidos) e o
  **operacional** (dentro do prazo / resolvidos + abertos vencidos na referência).
  Aberto ainda dentro do prazo fica fora do denominador operacional. Nesta base:
  148/180 = 82,2% contra 148/240 = 61,7% — reportar só o primeiro esconde a fila.
- A idade do backlog e o vencimento dos abertos usam a maior data de abertura como
  referência (ou `--referencia`), para o resultado ser reproduzível em qualquer dia
  de execução. Sem horário de abertura, idade é dias inteiros x 24h (conservador).
- **Dezembro/2026 é mês parcial** (dados até 23/12): o relatório marca isso e o volume
  dele não deve ser comparado ao de meses fechados sem o aviso.
- Tempo de resolução é resumido com média, **mediana e p90**: a média sozinha esconde
  os casos extremos que o usuário realmente sente.
- Cada insight carrega a evidência numérica e uma ação sugerida; recomendação sem
  número por trás não entra no relatório.

## Limitações

- **Dados sintéticos**: padrões e conclusões demonstram o método, não uma operação real.
- Sem horário de abertura/fechamento, não dá para medir primeira resposta nem
  tempo de espera por etapa — só tempo total de resolução informado no CSV.
- Satisfação existe só para resolvidos; quem abandonou a fila não aparece na nota.
- Os limiares de alerta (80% de SLA, 30 dias de backlog) são escolhas de estudo,
  documentadas no código, e devem ser calibrados com a meta de cada operação.
- O teto operacional de 8760h (1 ano) para tempo de resolução e SLA também é
  uma escolha de estudo: chamado legítimo acima disso é rejeitado para revisão
  da origem/unidade, não truncado nem aceito em silêncio. Operação com prazos
  maiores deve recalibrar a constante nos dois scripts de forma consistente.
- Não há visualização gráfica nesta V2; os gráficos ficam na versão Excel/SQL (V1).
- A limpeza conhece os domínios desta operação de estudo (categorias, equipes etc.);
  valor novo legítimo fora do domínio é rejeitado para revisão, não aceito em silêncio.

## Relação com a V1

A V1 (`dashboard-suporte-sql-excel/`) mostra o dashboard em Excel com fórmulas/gráficos,
o `schema.sql` relacional (equipes + chamados) e as consultas SQL com JOIN e os dois
SLAs. Esta V2 prova a etapa seguinte: limpar o dado bruto, automatizar a análise em
Python, testar o cálculo e transformar indicador em decisão de operação.
