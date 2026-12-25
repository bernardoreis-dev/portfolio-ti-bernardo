# Relatório de Operação de Suporte — Bernardo da Costa Reis

> Base **sintética** de estudo/portfólio, gerada para demonstrar método de análise. Não são dados reais de clientes nem de uma operação profissional.

Período da base: 2026-10-01 a 2026-12-23 · Data de referência do backlog/SLA operacional: 2026-12-23 · **2026-12 é mês parcial** (cobertura só até 2026-12-23); não comparar o volume dele com meses fechados sem esse aviso.

## KPIs principais

| Indicador | Valor |
|---|---:|
| Chamados analisados | 240 |
| Resolvidos | 180 (75%) |
| Abertos (backlog) | 60 |
| Tempo médio de resolução | 16,55 h |
| Tempo mediano de resolução | 14,2 h |
| Tempo p90 de resolução | 34,06 h |
| SLA dos resolvidos | 82,2% (148/180) |
| SLA operacional (inclui abertos vencidos) | 61,7% (148/240) |
| Abertos já vencidos na referência | 60 |
| Abertos ainda dentro do prazo | 0 |
| Resolvidos fora do SLA | 32 |
| Satisfação média | 4,35/5 |
| Notas 4 ou 5 | 85% |
| Idade média do backlog | 45,13 dias |
| Chamados abertos há mais de 30 dias | 43 |

## Insights acionáveis

### 1. SLA dos resolvidos esconde a fila vencida

- **Evidência:** O SLA dos resolvidos é 82,2% (148/180), mas há 60 chamados abertos já vencidos na referência 2026-12-23. Incluindo-os, o SLA operacional cai para 61,7% (148/240).
- **Ação sugerida:** Reportar os dois indicadores juntos e tratar aberto vencido como SLA já estourado na gestão diária da fila, não como problema futuro.

### 2. Demanda concentrada em poucas categorias

- **Evidência:** Sistema lento (43) e Acesso e senha (40) somam 83 de 240 chamados (34,6%).
- **Ação sugerida:** Atacar a causa raiz dessas duas categorias (base de conhecimento, autoatendimento e checklist de triagem) reduz mais volume do que melhorias genéricas na operação inteira.

### 3. SLA fraco justamente na prioridade Crítica

- **Evidência:** Só 66,7% dos 9 chamados de prioridade Crítica resolvidos cumpriram o SLA e ainda há 8 abertos nessa prioridade.
- **Ação sugerida:** Criar fila expressa com dono e alerta antes do vencimento (ex.: 50% e 80% do SLA) e revisar se a classificação de prioridade na triagem está correta.

### 4. SLA fraco justamente na prioridade Alta

- **Evidência:** Só 72,5% dos 40 chamados de prioridade Alta resolvidos cumpriram o SLA e ainda há 10 abertos nessa prioridade.
- **Ação sugerida:** Criar fila expressa com dono e alerta antes do vencimento (ex.: 50% e 80% do SLA) e revisar se a classificação de prioridade na triagem está correta.

### 5. Categorias que mais estouram o SLA

- **Evidência:** Menores cumprimentos de SLA: Acesso e senha (70%), Rede/Wi-Fi (70,4%), Impressora (72,7%).
- **Ação sugerida:** Mapear onde esses chamados esperam (fila, aprovação, peça, retorno do usuário) e criar roteiro de primeiro atendimento para cada uma; se a espera for externa, registrar o motivo no chamado.

### 6. Backlog envelhecido

- **Evidência:** 43 de 60 chamados abertos têm mais de 30 dias (idade média 45,13 dias, máxima 82 dias na data de referência 2026-12-23).
- **Ação sugerida:** Mutirão de backlog começando pelos mais antigos e pelos de maior prioridade, com decisão explícita para cada um: resolver, escalar com prazo ou fechar com retorno ao usuário.

### 7. Fila aberta concentrada em uma equipe

- **Evidência:** N1 concentra 19 dos 60 chamados abertos, com taxa de resolução de 71,6%.
- **Ação sugerida:** Rebalancear a distribuição ou reforçar temporariamente essa fila e revisar os escalados dela antes de abrir novos atendimentos.

### 8. Estourar o SLA custa satisfação

- **Evidência:** Satisfação média de 4,39/5 dentro do SLA contra 4,19/5 fora dele (32 resolvidos fora do prazo).
- **Ação sugerida:** Priorizar aviso proativo ao usuário quando o prazo estiver em risco: mesmo sem resolver, comunicação reduz o impacto percebido do atraso.

### 9. Base consistente para medir SLA

- **Evidência:** Nenhuma divergência entre o campo sla_cumprido e a regra tempo_resolucao_h <= sla_h nos chamados resolvidos.
- **Ação sugerida:** Manter essa conferência automática na rotina: indicador confiável é pré-requisito para cobrar meta de qualquer equipe.

## Recomendações de operação

1. Revisar diariamente a fila por prioridade e idade (não só por ordem de chegada), começando por Crítica/Alta perto do vencimento do SLA.
2. Registrar motivo de espera em todo chamado parado (usuário, fornecedor, aprovação) para separar atraso da equipe de atraso externo na próxima análise.
3. Publicar roteiros curtos de primeiro atendimento para as categorias de maior volume e medir se o volume repetido cai no mês seguinte.
4. Zerar ou decidir todos os chamados abertos há mais de 30 dias em um mutirão com prazo e dono por chamado.
5. Implantar alertas em 50% e 80% do SLA para prioridades Crítica e Alta, com escalonamento automático ao vencer 80% sem resolução ou registro de andamento. A base não mede primeira resposta, portanto esse indicador precisa ser coletado antes de virar meta.
6. Repetir esta análise a cada fechamento de mês com a mesma base de cálculo, comparando taxa de resolução, SLA por prioridade e idade do backlog.

## Detalhamento

### Por categoria

| Grupo | Chamados | Resolvidos | Abertos | Taxa de resolução | Tempo médio (h) | SLA dos resolvidos | Satisfação |
|---|---:|---:|---:|---:|---:|---:|---:|
| Sistema lento | 43 | 32 | 11 | 74,4% | 12,96 | 87,5% | 4,38 |
| Acesso e senha | 40 | 30 | 10 | 75% | 17,55 | 70% | 4,33 |
| Rede/Wi-Fi | 37 | 27 | 10 | 73% | 17,81 | 70,4% | 4,56 |
| PDV/Caixa | 34 | 28 | 6 | 82,4% | 19,03 | 92,9% | 4,43 |
| Impressora | 28 | 22 | 6 | 78,6% | 13,05 | 72,7% | 4,09 |
| Software | 21 | 16 | 5 | 76,2% | 19,68 | 87,5% | 4,25 |
| Hardware | 21 | 13 | 8 | 61,9% | 12,08 | 100% | 4,23 |
| E-mail | 16 | 12 | 4 | 75% | 22,11 | 91,7% | 4,42 |

### Por prioridade

| Grupo | Chamados | Resolvidos | Abertos | Taxa de resolução | Tempo médio (h) | SLA dos resolvidos | Satisfação |
|---|---:|---:|---:|---:|---:|---:|---:|
| Crítica | 17 | 9 | 8 | 52,9% | 2,99 | 66,7% | 4,11 |
| Alta | 50 | 40 | 10 | 80% | 6,04 | 72,5% | 4,25 |
| Média | 105 | 81 | 24 | 77,1% | 15,22 | 81,5% | 4,32 |
| Baixa | 68 | 50 | 18 | 73,5% | 29,56 | 94% | 4,52 |

### Por equipe

| Grupo | Chamados | Resolvidos | Abertos | Taxa de resolução | Tempo médio (h) | SLA dos resolvidos | Satisfação |
|---|---:|---:|---:|---:|---:|---:|---:|
| Sistemas | 57 | 43 | 14 | 75,4% | 17,55 | 74,4% | 4,19 |
| N1 | 67 | 48 | 19 | 71,6% | 16,83 | 83,3% | 4,48 |
| Infraestrutura | 65 | 48 | 17 | 73,8% | 14,77 | 81,2% | 4,19 |
| N2 | 51 | 41 | 10 | 80,4% | 17,27 | 90,2% | 4,56 |

### Por canal

| Grupo | Chamados | Resolvidos | Abertos | Taxa de resolução | Tempo médio (h) | SLA dos resolvidos | Satisfação |
|---|---:|---:|---:|---:|---:|---:|---:|
| Portal | 58 | 45 | 13 | 77,6% | 14,66 | 84,4% | 4,18 |
| E-mail | 66 | 51 | 15 | 77,3% | 18,95 | 78,4% | 4,24 |
| Telefone | 62 | 44 | 18 | 71% | 15,09 | 81,8% | 4,5 |
| Presencial | 54 | 40 | 14 | 74,1% | 17,23 | 85% | 4,53 |

### Por mês de abertura

| Grupo | Chamados | Resolvidos | Abertos | Taxa de resolução | Tempo médio (h) | SLA dos resolvidos | Satisfação |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2026-10 | 73 | 49 | 24 | 67,1% | 17,16 | 83,7% | 4,37 |
| 2026-11 | 110 | 85 | 25 | 77,3% | 16,37 | 83,5% | 4,35 |
| 2026-12 | 57 | 46 | 11 | 80,7% | 16,24 | 78,3% | 4,33 |

## Método e limitações

- KPIs calculados por `analise_suporte.py` (somente biblioteca padrão), com validação de colunas, datas, números e IDs duplicados.
- Há dois SLAs: o **dos resolvidos** (dentro do prazo / resolvidos) e o **operacional** (dentro do prazo / resolvidos + abertos vencidos na referência). Aberto ainda dentro do prazo fica fora do denominador operacional, porque ainda pode cumprir o SLA. Reportar só o primeiro esconde a fila vencida.
- A idade do backlog e o vencimento dos abertos usam a maior data de abertura da base como referência (ou `--referencia`), para o resultado ser reproduzível. Sem horário de abertura, a idade é contada em dias inteiros x 24h — aproximação conservadora.
- O último mês da base pode ser parcial (cobertura termina antes do fim do mês); volume mensal só é comparável entre meses fechados ou com o aviso de parcialidade.
- Dados sintéticos: os padrões servem para demonstrar o método; nenhuma conclusão aqui descreve uma empresa ou operação real.
