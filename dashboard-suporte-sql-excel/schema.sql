-- Schema do Dashboard de Operação de Suporte — Bernardo da Costa Reis
-- Base sintética de estudo (240 chamados), criada para portfólio.
--
-- Compatibilidade: o DDL abaixo usa apenas recursos comuns a
-- PostgreSQL e SQLite (tipos DATE/NUMERIC/TEXT, CHECK, chave
-- estrangeira e ON CONFLICT DO NOTHING). No SQLite, ative a
-- verificação de chaves estrangeiras na conexão:
--   PRAGMA foreign_keys = ON;
--
-- Modelo: `equipes` é a dimensão; `chamados.equipe_id` referencia
-- `equipes.id`. O CSV de origem traz o NOME da equipe, por isso há
-- também uma tabela de staging (`chamados_importacao`) e, ao final,
-- o INSERT ... SELECT com JOIN que resolve nome -> id.

CREATE TABLE IF NOT EXISTS equipes (
    id        INTEGER PRIMARY KEY,
    nome      TEXT NOT NULL UNIQUE,
    descricao TEXT
);

CREATE TABLE IF NOT EXISTS chamados (
    ticket_id         TEXT PRIMARY KEY,
    data_abertura     DATE NOT NULL,
    categoria         TEXT NOT NULL,
    canal             TEXT NOT NULL,
    prioridade        TEXT NOT NULL
                      CHECK (prioridade IN ('Crítica', 'Alta', 'Média', 'Baixa')),
    status            TEXT NOT NULL,
    equipe_id         INTEGER NOT NULL REFERENCES equipes (id),
    tempo_resolucao_h NUMERIC(10, 2)
                      CHECK (tempo_resolucao_h IS NULL OR tempo_resolucao_h >= 0),
    sla_h             NUMERIC(10, 2) NOT NULL CHECK (sla_h > 0),
    sla_cumprido      TEXT NOT NULL
                      CHECK (sla_cumprido IN ('Sim', 'Não', 'Em aberto')),
    satisfacao        INTEGER
                      CHECK (satisfacao IS NULL OR satisfacao BETWEEN 1 AND 5)
);

CREATE INDEX IF NOT EXISTS idx_chamados_equipe
    ON chamados (equipe_id);
CREATE INDEX IF NOT EXISTS idx_chamados_abertura
    ON chamados (data_abertura);
CREATE INDEX IF NOT EXISTS idx_chamados_status
    ON chamados (status);

-- Equipes presentes na base sintética (ids estáveis para o JOIN).
INSERT INTO equipes (id, nome, descricao) VALUES
    (1, 'N1',             'Primeiro atendimento'),
    (2, 'N2',             'Suporte especializado / escalonamentos'),
    (3, 'Infraestrutura', 'Rede, hardware e serviços de base'),
    (4, 'Sistemas',       'Aplicações e sistemas internos')
ON CONFLICT (nome) DO NOTHING;

-- Staging: espelha o CSV (equipe como texto) para importação.
-- Importe base_chamados_suporte.csv para cá com a ferramenta do
-- banco (COPY no PostgreSQL, .import no SQLite) e depois execute,
-- nesta ordem, a validação de órfãos e a carga comentadas abaixo.
CREATE TABLE IF NOT EXISTS chamados_importacao (
    ticket_id         TEXT,
    data_abertura     DATE,
    categoria         TEXT,
    canal             TEXT,
    prioridade        TEXT,
    status            TEXT,
    equipe            TEXT,
    tempo_resolucao_h NUMERIC(10, 2),
    sla_h             NUMERIC(10, 2),
    sla_cumprido      TEXT,
    satisfacao        INTEGER
);

-- 1) VALIDAÇÃO OBRIGATÓRIA DE ÓRFÃOS (executar após importar o CSV
--    para o staging e ANTES da carga). Deve retornar ZERO linhas.
--    Se retornar algum chamado, a equipe do CSV não existe em
--    `equipes`: corrija o nome no staging ou cadastre a equipe e
--    repita a validação. Não prossiga com órfãos.
--
-- SELECT i.ticket_id, i.equipe AS equipe_sem_cadastro
-- FROM chamados_importacao AS i
-- LEFT JOIN equipes AS e ON e.nome = i.equipe
-- WHERE e.id IS NULL
-- ORDER BY i.ticket_id;
--
-- 2) Carga staging -> modelo, resolvendo o nome da equipe para o id.
--    O LEFT JOIN é proposital: se a validação acima for ignorada e
--    houver órfão, e.id vem NULL e o NOT NULL de chamados.equipe_id
--    aborta o INSERT inteiro (PostgreSQL e SQLite), sem carga
--    parcial nem descarte silencioso. Não troque por JOIN/INNER JOIN
--    nem acrescente WHERE e.id IS NOT NULL: isso esconderia o órfão.
--    Em caso de erro dentro da transação, execute ROLLBACK, corrija
--    o staging/equipes e repita desde a validação.
--
-- BEGIN;
-- INSERT INTO chamados (
--     ticket_id, data_abertura, categoria, canal, prioridade, status,
--     equipe_id, tempo_resolucao_h, sla_h, sla_cumprido, satisfacao
-- )
-- SELECT i.ticket_id, i.data_abertura, i.categoria, i.canal,
--        i.prioridade, i.status, e.id, i.tempo_resolucao_h, i.sla_h,
--        i.sla_cumprido, i.satisfacao
-- FROM chamados_importacao AS i
-- LEFT JOIN equipes AS e ON e.nome = i.equipe;
-- COMMIT;
