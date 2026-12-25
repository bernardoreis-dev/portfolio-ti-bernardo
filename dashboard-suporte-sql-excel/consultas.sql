-- Dashboard de Operação de Suporte — Bernardo da Costa Reis
-- Base sintética de estudo (240 chamados), criada para portfólio.
-- Execute schema.sql antes (cria `equipes` e `chamados`).
--
-- Dialeto: consultas 1-6 usam SQL comum a PostgreSQL e SQLite.
-- A consulta 7 (SLA operacional) precisa de aritmética de datas,
-- que difere entre os bancos: rode SOMENTE a variante do seu banco.
--
-- Definições de SLA (importante — são dois indicadores diferentes):
--   * SLA dos resolvidos = resolvidos dentro do prazo / resolvidos.
--     Nesta base: 148 / 180 = 82,2%. Ignora quem ainda está na fila.
--   * SLA operacional = resolvidos dentro do prazo /
--     (resolvidos + abertos já vencidos na data de referência).
--     Aberto vencido = idade na referência maior que o sla_h.
--     Aberto ainda dentro do prazo fica FORA do denominador, porque
--     ainda pode cumprir o SLA. Na referência 2026-12-23, os 60
--     abertos já estavam vencidos (o mais recente abriu em
--     2026-12-20, com SLA máximo de 48h), logo:
--     148 / (180 + 60) = 148 / 240 = 61,7%.
--   Como a base só tem a data (sem horário) de abertura, a idade é
--   contada em dias inteiros x 24h — aproximação conservadora.

-- 1) Volume e resolução por categoria
SELECT categoria,
       COUNT(*) AS chamados,
       SUM(CASE WHEN status = 'Resolvido' THEN 1 ELSE 0 END) AS resolvidos,
       ROUND(100.0 * AVG(CASE WHEN status = 'Resolvido' THEN 1 ELSE 0 END), 1) AS taxa_resolucao_pct,
       ROUND(AVG(tempo_resolucao_h), 1) AS tempo_medio_h
FROM chamados
GROUP BY categoria
ORDER BY chamados DESC;

-- 2) SLA dos resolvidos por prioridade (denominador: só resolvidos)
SELECT prioridade,
       COUNT(*) AS resolvidos,
       SUM(CASE WHEN sla_cumprido = 'Sim' THEN 1 ELSE 0 END) AS dentro_do_sla,
       ROUND(100.0 * AVG(CASE WHEN sla_cumprido = 'Sim' THEN 1 ELSE 0 END), 1) AS sla_resolvidos_pct
FROM chamados
WHERE status = 'Resolvido'
GROUP BY prioridade
ORDER BY CASE prioridade WHEN 'Crítica' THEN 1 WHEN 'Alta' THEN 2 WHEN 'Média' THEN 3 ELSE 4 END;

-- 3) Evolução mensal
-- ATENÇÃO: dezembro/2026 é mês PARCIAL nesta base — há chamados só
-- até 2026-12-23. Comparar o volume de dezembro com meses fechados
-- (outubro/novembro) sem esse aviso faz parecer que a demanda caiu.
SELECT SUBSTR(CAST(data_abertura AS TEXT), 1, 7) AS mes,
       CASE WHEN SUBSTR(CAST(data_abertura AS TEXT), 1, 7) = '2026-12'
            THEN 'parcial (até 2026-12-23)'
            ELSE 'fechado'
       END AS cobertura,
       COUNT(*) AS chamados,
       ROUND(AVG(tempo_resolucao_h), 1) AS tempo_medio_h,
       ROUND(AVG(satisfacao), 2) AS satisfacao_media
FROM chamados
GROUP BY mes, cobertura
ORDER BY mes;

-- 4) Fila atual por equipe e status (JOIN com a dimensão equipes)
SELECT e.nome AS equipe,
       c.status,
       COUNT(*) AS chamados_abertos
FROM chamados AS c
JOIN equipes AS e ON e.id = c.equipe_id
WHERE c.status <> 'Resolvido'
GROUP BY e.nome, c.status
ORDER BY e.nome, chamados_abertos DESC;

-- 5) Desempenho por equipe (JOIN): volume, resolução e SLA resolvidos
SELECT e.nome AS equipe,
       COUNT(*) AS chamados,
       SUM(CASE WHEN c.status = 'Resolvido' THEN 1 ELSE 0 END) AS resolvidos,
       SUM(CASE WHEN c.status <> 'Resolvido' THEN 1 ELSE 0 END) AS abertos,
       ROUND(100.0 * AVG(CASE WHEN c.status = 'Resolvido' THEN 1 ELSE 0 END), 1) AS taxa_resolucao_pct,
       ROUND(
           100.0 * SUM(CASE WHEN c.status = 'Resolvido' AND c.sla_cumprido = 'Sim' THEN 1 ELSE 0 END)
           / NULLIF(SUM(CASE WHEN c.status = 'Resolvido' THEN 1 ELSE 0 END), 0),
           1
       ) AS sla_resolvidos_pct
FROM chamados AS c
JOIN equipes AS e ON e.id = c.equipe_id
GROUP BY e.nome
ORDER BY chamados DESC;

-- 6) Categorias que mais estouram o SLA (entre resolvidos)
SELECT categoria,
       COUNT(*) AS resolvidos,
       SUM(CASE WHEN sla_cumprido = 'Não' THEN 1 ELSE 0 END) AS fora_sla,
       ROUND(100.0 * AVG(CASE WHEN sla_cumprido = 'Não' THEN 1 ELSE 0 END), 1) AS fora_sla_pct
FROM chamados
WHERE status = 'Resolvido'
GROUP BY categoria
ORDER BY fora_sla_pct DESC;

-- 7) SLA dos resolvidos x SLA operacional (referência 2026-12-23)
-- Numerador comum: resolvidos dentro do prazo.
-- Denominador operacional: resolvidos + abertos vencidos na
-- referência. Resultado esperado nesta base: 148/180 = 82,2% e
-- 148/240 = 61,7%, com 60 abertos vencidos e 0 dentro do prazo.

-- 7a) Variante PostgreSQL
SELECT
    SUM(CASE WHEN status = 'Resolvido' AND sla_cumprido = 'Sim' THEN 1 ELSE 0 END)
        AS resolvidos_dentro_sla,
    SUM(CASE WHEN status = 'Resolvido' THEN 1 ELSE 0 END)
        AS resolvidos,
    SUM(CASE WHEN status <> 'Resolvido'
              AND (DATE '2026-12-23' - data_abertura) * 24 > sla_h
             THEN 1 ELSE 0 END)
        AS abertos_vencidos,
    SUM(CASE WHEN status <> 'Resolvido'
              AND (DATE '2026-12-23' - data_abertura) * 24 <= sla_h
             THEN 1 ELSE 0 END)
        AS abertos_dentro_do_prazo,
    ROUND(
        100.0 * SUM(CASE WHEN status = 'Resolvido' AND sla_cumprido = 'Sim' THEN 1 ELSE 0 END)
        / NULLIF(SUM(CASE WHEN status = 'Resolvido' THEN 1 ELSE 0 END), 0),
        1
    ) AS sla_resolvidos_pct,
    ROUND(
        100.0 * SUM(CASE WHEN status = 'Resolvido' AND sla_cumprido = 'Sim' THEN 1 ELSE 0 END)
        / NULLIF(
            SUM(CASE WHEN status = 'Resolvido' THEN 1 ELSE 0 END)
            + SUM(CASE WHEN status <> 'Resolvido'
                        AND (DATE '2026-12-23' - data_abertura) * 24 > sla_h
                       THEN 1 ELSE 0 END),
            0
        ),
        1
    ) AS sla_operacional_pct
FROM chamados;

-- 7b) Variante SQLite (mesma regra; julianday no lugar da subtração
-- de datas do PostgreSQL)
SELECT
    SUM(CASE WHEN status = 'Resolvido' AND sla_cumprido = 'Sim' THEN 1 ELSE 0 END)
        AS resolvidos_dentro_sla,
    SUM(CASE WHEN status = 'Resolvido' THEN 1 ELSE 0 END)
        AS resolvidos,
    SUM(CASE WHEN status <> 'Resolvido'
              AND (julianday('2026-12-23') - julianday(data_abertura)) * 24 > sla_h
             THEN 1 ELSE 0 END)
        AS abertos_vencidos,
    SUM(CASE WHEN status <> 'Resolvido'
              AND (julianday('2026-12-23') - julianday(data_abertura)) * 24 <= sla_h
             THEN 1 ELSE 0 END)
        AS abertos_dentro_do_prazo,
    ROUND(
        100.0 * SUM(CASE WHEN status = 'Resolvido' AND sla_cumprido = 'Sim' THEN 1 ELSE 0 END)
        / NULLIF(SUM(CASE WHEN status = 'Resolvido' THEN 1 ELSE 0 END), 0),
        1
    ) AS sla_resolvidos_pct,
    ROUND(
        100.0 * SUM(CASE WHEN status = 'Resolvido' AND sla_cumprido = 'Sim' THEN 1 ELSE 0 END)
        / NULLIF(
            SUM(CASE WHEN status = 'Resolvido' THEN 1 ELSE 0 END)
            + SUM(CASE WHEN status <> 'Resolvido'
                        AND (julianday('2026-12-23') - julianday(data_abertura)) * 24 > sla_h
                       THEN 1 ELSE 0 END),
            0
        ),
        1
    ) AS sla_operacional_pct
FROM chamados;
