# Portfólio de TI — Bernardo da Costa Reis

Técnico em Informática pelo Firjan SENAI Petrópolis (1.200h), jovem aprendiz como operador de caixa e buscando primeira oportunidade remota ou híbrida em Petrópolis, com foco em suporte técnico N1 e projetos em QA/dados.

Projetos de estudo com dados sintéticos, mocks e API pública; ferramentas em retomada prática, sem alegar experiência profissional formal em TI.

## Comece por aqui

### Suporte N1 — [Triagem e runbooks](suporte-saas-runbooks/)
Simulador Python de triagem por categoria, impacto, urgência, prioridade P1–P4, SLA e escalonamento. São **41 testes**, incluindo regressões de frases reais: phishing/link suspeito escala para Segurança, link legítimo de redefinir senha expirado não escala, “caixa de entrada” é E-mail (não PDV), negação contextual é respeitada, loja inteira sem vender e nenhum caixa finalizando venda viram P1 e empresa inteira sem e-mail tem impacto máximo. Acompanham sete runbooks: login/MFA, sistema lento, API, impressora, rede/Wi-Fi/VPN, PDV/caixa e e-mail/phishing.

### Suporte N1 — [Laboratório GLPI executado](glpi-laboratorio-suporte/)
GLPI 12.0.3 local em Docker/WSL 2 (só `127.0.0.1`), contas padrão desativadas, fila Suporte N1, categorias e solicitante fictícia. Três chamados executados e fechados em 25/12/2026, cada um com artigo de KB: spooler `Stopped + Disabled` corrigido temporariamente e validado com impressora virtual/PDF; suspeita de DNS investigada com controle negativo e **sem alteração** por falta de evidência; conta fictícia ativa validada por login, sem reset e sem pedir senha. Limitações declaradas: validação da solicitante simulada, sem impressora física, DNS interno ou AD/IdP reais. Detalhes em [`EVIDENCIAS.md`](glpi-laboratorio-suporte/EVIDENCIAS.md).

### QA — [Testes de contrato de API](v2-qa-api-automatizado/)
Suíte Python com mocks e plano de testes: **31 testes** de status HTTP, schema/tipos, campos obrigatórios, 404, erro 500, timeout, JSON inválido/estrito e query string no mock, sem depender de rede.
Versão inicial: [coleção Postman](qa-api-postman/), com oito casos/requisições e observação de melhoria sobre resposta 404 sem corpo padronizado.

### Dados — [Indicadores de operação de suporte](v2-dashboard-suporte/)
Automação Python com validação/limpeza de CSV sujo, KPIs, mediana/p90, backlog, relatório e **38 testes**. Na base sintética de 240 chamados, o **SLA dos resolvidos é 82,2%** (148/180); incluindo os 60 abertos vencidos em 23/12/2026, o **SLA operacional cai para 61,7%** (148/240). Dezembro é mês parcial até 23/12.
Versão inicial: [Excel + SQL](dashboard-suporte-sql-excel/), com workbook, `schema.sql`, tabelas `equipes`/`chamados` e consultas com JOIN.

## Qualidade

São **110 testes automatizados** no total, executados pelo workflow em `.github/workflows/tests.yml` a cada push ou pull request.

## Resumo e contato

- `Portfolio-TI-Bernardo-da-Costa-Reis.pdf`
- LinkedIn: https://www.linkedin.com/in/bernardo-da-costa-reis/
- GitHub: https://github.com/bernardoreis-dev
- E-mail: bernardodacostareis@gmail.com
