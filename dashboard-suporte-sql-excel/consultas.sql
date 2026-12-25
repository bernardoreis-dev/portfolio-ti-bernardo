-- Dashboard de Operação de Suporte — Bernardo da Costa Reis
-- Base sintética de estudo (240 chamados), criada para portfólio.
-- Dialeto: SQL padrão / PostgreSQL.

-- 1) Volume e resolução por categoria
SELECT categoria,
       COUNT(*) AS chamados,
       SUM(CASE WHEN status = 'Resolvido' THEN 1 ELSE 0 END) AS resolvidos,
       ROUND(100.0 * AVG(CASE WHEN status = 'Resolvido' THEN 1 ELSE 0 END), 1) AS taxa_resolucao_pct,
       ROUND(AVG(tempo_resolucao_h), 1) AS tempo_medio_h
FROM chamados_suporte
GROUP BY categoria
ORDER BY chamados DESC;

-- 2) Cumprimento de SLA por prioridade
SELECT prioridade,
       COUNT(*) AS resolvidos,
       ROUND(100.0 * AVG(CASE WHEN sla_cumprido = 'Sim' THEN 1 ELSE 0 END), 1) AS sla_pct
FROM chamados_suporte
WHERE status = 'Resolvido'
GROUP BY prioridade
ORDER BY CASE prioridade WHEN 'Crítica' THEN 1 WHEN 'Alta' THEN 2 WHEN 'Média' THEN 3 ELSE 4 END;

-- 3) Evolução mensal
SELECT DATE_TRUNC('month', data_abertura) AS mes,
       COUNT(*) AS chamados,
       ROUND(AVG(tempo_resolucao_h), 1) AS tempo_medio_h,
       ROUND(AVG(satisfacao), 2) AS satisfacao_media
FROM chamados_suporte
GROUP BY 1
ORDER BY 1;

-- 4) Fila atual por equipe e status
SELECT equipe, status, COUNT(*) AS chamados
FROM chamados_suporte
WHERE status <> 'Resolvido'
GROUP BY equipe, status
ORDER BY equipe, chamados DESC;

-- 5) Categorias que mais estouram SLA
SELECT categoria,
       COUNT(*) AS resolvidos,
       SUM(CASE WHEN sla_cumprido = 'Não' THEN 1 ELSE 0 END) AS fora_sla,
       ROUND(100.0 * AVG(CASE WHEN sla_cumprido = 'Não' THEN 1 ELSE 0 END), 1) AS fora_sla_pct
FROM chamados_suporte
WHERE status = 'Resolvido'
GROUP BY categoria
ORDER BY fora_sla_pct DESC;
