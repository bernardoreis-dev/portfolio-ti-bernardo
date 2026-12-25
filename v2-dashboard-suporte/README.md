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

# Testes automatizados (16 testes, valores calculados à mão)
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
240 chamados · 180 resolvidos (75.0%) · SLA 82.2% · satisfação 4.35/5
```

## O que o script faz

1. **Valida a entrada** — colunas obrigatórias, datas ISO, números, `sla_h > 0`,
   `ticket_id` vazio ou duplicado. Erro aponta a linha exata do CSV.
2. **Calcula KPIs** — volume, taxa de resolução, tempo médio/mediano/p90 de resolução,
   SLA cumprido, satisfação média e % de notas 4–5, idade do backlog e abertos antigos.
3. **Quebra por categoria, prioridade, equipe, canal e mês** — cada grupo com volume,
   resolvidos, abertos, taxa de resolução, tempo médio, SLA e satisfação.
4. **Confere a qualidade do dado** — verifica se o campo `sla_cumprido` bate com a
   regra `tempo_resolucao_h <= sla_h` antes de confiar no indicador.
5. **Gera insights com evidência e ação** — regras com limiares explícitos no código
   (ex.: SLA abaixo de 80% em prioridade Crítica/Alta vira alerta; categoria só entra
   no ranking de pior SLA com pelo menos 10 resolvidos, para não concluir de amostra pequena).
6. **Escreve o relatório em Markdown** (para ler/compartilhar) **e JSON** (para outra
   ferramenta consumir os mesmos números).

## Achados na base de estudo

Exemplos do que o relatório aponta automaticamente nesta base sintética:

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
├── dados/
│   └── base_chamados_suporte.csv   # base sintética (cópia da V1, para rodar isolado)
├── relatorios/
│   ├── relatorio-operacao-suporte.md    # relatório gerado
│   └── relatorio-operacao-suporte.json  # mesmos dados, estruturados
└── tests/
    └── test_analise_suporte.py  # testes com unittest
```

## Método

- SLA é medido **só sobre resolvidos**; abertos entram no backlog e na idade da fila.
- A idade do backlog usa a maior data de abertura como referência (ou `--referencia`),
  para o resultado ser reproduzível em qualquer dia de execução.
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
- Não há visualização gráfica nesta V2; os gráficos ficam na versão Excel/SQL (V1).

## Relação com a V1

A V1 (`dashboard-suporte-sql-excel/`) mostra o dashboard em Excel com fórmulas/gráficos
e as cinco consultas SQL equivalentes. Esta V2 prova a etapa seguinte: automatizar a
análise em Python, testar o cálculo e transformar indicador em decisão de operação.
