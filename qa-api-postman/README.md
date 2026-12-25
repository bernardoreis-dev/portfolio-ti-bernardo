# QA de API REST com Postman — Bernardo da Costa Reis

Projeto prático de portfólio para demonstrar fundamentos de **QA/Testes de API REST** usando a API pública JSONPlaceholder.

## Cobertura

- GET de coleção e de recurso individual.
- POST, PUT e DELETE simulados pela API pública.
- Cenários negativos com ID inexistente e rota inexistente (`PM-CT-08`), ambos esperando `404`.
- No `PM-CT-08`, assertions verificam também ausência de sinais óbvios de vazamento de erro interno no corpo, como stack trace, caminho interno ou trecho de SQL.
- Validação de status HTTP, campos obrigatórios, tipos básicos e tempo de resposta.
- Oito casos documentados em `casos-de-teste.csv` e oito requisições correspondentes na coleção Postman.

## Arquivos

- `QA-API-Postman-Bernardo-da-Costa-Reis.postman_collection.json` — coleção importável no Postman.
- `casos-de-teste.csv` — matriz resumida de cenários e resultados esperados.
- `relatorio-de-defeito-exemplo.md` — exemplo de classificação correta: `404` com `{}` sem requisito de corpo é observação/sugestão de melhoria, não defeito confirmado; o texto mostra como viraria defeito se existisse requisito aprovado.

## Limitação importante: API pública e mocks não são aplicação real

Este projeto e a suíte automatizada complementar provam fundamentos de contrato HTTP, assertions e pensamento negativo. Eles **não provam** que uma aplicação real foi testada de ponta a ponta:

- JSONPlaceholder é uma API pública de estudo; escrita é simulada e não há regra de negócio, autenticação real, banco próprio ou impacto para usuário.
- Testes com mocks validam se o cliente/validadores reagem como esperado a respostas controladas; eles não descobrem, sozinhos, defeitos de interface, integração, sessão, dados ou ambiente de um produto real.
- Defeito de verdade exige requisito/critério de aceite, reprodução em ambiente identificado e evidência. Sem requisito, o registro honesto é observação ou sugestão.

## Próximo passo planejado

Executar manualmente o plano em `../qa-web-saucedemo/` contra o site de prática SauceDemo, preencher resultado obtido e evidências somente após a execução, e rodar o teste Playwright em ambiente com dependências instaladas. Até lá, nenhum caso web deve ser marcado como aprovado e nenhum defeito deve ser inventado.

## Observação honesta

Projeto de estudo/portfólio com API pública. Não representa teste em sistema produtivo nem experiência profissional formal de QA.
