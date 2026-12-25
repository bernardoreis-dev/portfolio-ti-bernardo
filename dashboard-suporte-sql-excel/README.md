# Dashboard de Operação de Suporte — Bernardo da Costa Reis

Projeto prático de portfólio em **Excel + SQL**, criado para demonstrar análise de indicadores de suporte técnico.

## Perguntas respondidas
- Quais categorias concentram mais chamados?
- Qual é a taxa de resolução e o tempo médio?
- Qual é o SLA dos resolvidos — e o SLA operacional, incluindo a fila vencida?
- Como volume e satisfação evoluem por mês (com dezembro parcial)?
- Onde está a fila aberta por equipe/status e como cada equipe desempenha?

## Arquivos
- `Dashboard-Suporte-Bernardo-da-Costa-Reis.xlsx` — dashboard com fórmulas vivas, valores calculados embutidos (recalculado no LibreOffice, então pré-visualizadores mostram os números) e gráficos. Na aba Dados, `data_abertura` é data real, não texto.
- `base_chamados_suporte.csv` — base sintética com 240 chamados (2026-10-01 a 2026-12-23).
- `schema.sql` — modelo relacional portátil (PostgreSQL/SQLite): tabela `equipes`, tabela `chamados` com chave estrangeira `equipe_id`, staging de importação, validação obrigatória de equipes órfãs (`LEFT JOIN ... WHERE e.id IS NULL`) e carga com `LEFT JOIN` que aborta em vez de descartar chamado sem equipe cadastrada.
- `consultas.sql` — consultas de análise, incluindo JOIN com `equipes` e os dois SLAs.
- `grafico-dashboard.png` — imagem dos gráficos do painel.

## Os dois SLAs (não confundir)
- **SLA dos resolvidos** = resolvidos dentro do prazo / resolvidos = **148/180 = 82,2%**. Ignora quem ainda está na fila.
- **SLA operacional** = resolvidos dentro do prazo / (resolvidos + abertos já vencidos na data de referência). Aberto ainda dentro do prazo fica fora do denominador, porque ainda pode cumprir o SLA. Na referência **2026-12-23**, os 60 abertos já estavam vencidos (o mais recente abriu em 2026-12-20, com SLA máximo de 48h), logo **148/240 = 61,7%**.

Como a base só tem a data (sem horário) de abertura, a idade do aberto é contada em dias inteiros × 24h — aproximação conservadora, declarada nas consultas e no relatório da V2.

## Mês parcial
Dezembro/2026 tem chamados só até **23/12**. O volume dele (57) não é comparável ao de outubro (73) e novembro (110), meses fechados, sem o aviso de parcialidade — que está no dashboard, na consulta mensal e no relatório.

## Como rodar o SQL
1. Execute `schema.sql` no PostgreSQL ou SQLite (no SQLite: `PRAGMA foreign_keys = ON;`).
2. Importe `base_chamados_suporte.csv` para a tabela de staging `chamados_importacao` (COPY no PostgreSQL, `.import` no SQLite).
3. Rode a validação de órfãos comentada no fim do `schema.sql` (`LEFT JOIN equipes ... WHERE e.id IS NULL`). Ela deve retornar zero linhas; se retornar algum chamado, corrija o nome da equipe no staging ou cadastre a equipe antes de continuar.
4. Rode a carga `INSERT ... SELECT` com `LEFT JOIN` comentada logo depois da validação. Se um órfão escapar, `equipe_id` vem NULL e o `NOT NULL` aborta o INSERT inteiro, sem perda silenciosa nem carga parcial.
5. Execute `consultas.sql`; na consulta 7, rode só a variante do seu banco (7a PostgreSQL ou 7b SQLite), porque a aritmética de datas difere.

## Observação honesta
Os dados são sintéticos e o projeto é de estudo/portfólio. Ele demonstra método e ferramentas em retomada prática, não experiência profissional em uma operação real.
