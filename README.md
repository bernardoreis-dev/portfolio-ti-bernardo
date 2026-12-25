# Portfólio de TI — Bernardo da Costa Reis

Projetos práticos, executáveis e testados para demonstrar competências em **suporte técnico, dados e QA júnior**.

Sou Técnico em Informática pelo Firjan SENAI Petrópolis (1.200h). As ferramentas estão em retomada prática; estes projetos mostram método, documentação, automação e raciocínio de operação sem alegar experiência profissional formal.

## Projetos

### 1. Dashboard de Operação de Suporte — Excel + SQL + Python
- [`dashboard-suporte-sql-excel/`](dashboard-suporte-sql-excel/) — workbook com fórmulas e gráficos, base sintética de 240 chamados, CSV e cinco consultas SQL.
- [`v2-dashboard-suporte/`](v2-dashboard-suporte/) — automação em Python somente com biblioteca padrão: validação da base, KPIs, mediana/p90, SLA, backlog, relatório Markdown/JSON, insights acionáveis e **16 testes automatizados**.

### 2. QA de API REST — Postman + automação Python
- [`qa-api-postman/`](qa-api-postman/) — coleção Postman, oito casos documentados e modelo de relatório de defeito.
- [`v2-qa-api-automatizado/`](v2-qa-api-automatizado/) — testes de contrato em Python com mocks e plano de testes: status HTTP, schema/tipos, campos obrigatórios, 404, erro 500, timeout, JSON inválido e **25 testes automatizados** sem depender de rede.

### 3. Suporte SaaS/N1 — triagem e runbooks
- [`suporte-saas-runbooks/`](suporte-saas-runbooks/) — simulador Python de triagem por categoria, impacto, urgência, prioridade P1–P4, SLA e escalonamento, com **10 testes automatizados** e seis runbooks: login/MFA, sistema lento, erro de API, impressora, rede/Wi-Fi/VPN e PDV/caixa.

### Resumo visual
- `Portfolio-TI-Bernardo-da-Costa-Reis.pdf`

## Qualidade

São **51 testes automatizados** no total. O workflow em `.github/workflows/tests.yml` executa as três suítes Python no GitHub Actions a cada push ou pull request.

## Honestidade dos dados

Os projetos usam **dados sintéticos, mocks e API pública de estudo**. Não há dados reais de clientes, sistemas produtivos nem alegação de experiência formal anterior em help desk, dados ou QA. O objetivo é demonstrar capacidade prática atual e evolução verificável.

## Contato

- LinkedIn: https://www.linkedin.com/in/bernardo-da-costa-reis/
- GitHub: https://github.com/bernardoreis-dev
- E-mail: bernardodacostareis@gmail.com
