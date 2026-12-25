# Plano de testes — QA de API REST automatizado

**Autor:** Bernardo da Costa Reis · **Tipo:** projeto de estudo/portfólio
**Objeto:** contrato de API REST no formato da API pública JSONPlaceholder
**Execução:** `python -m unittest discover -s tests -v` (sem rede, mocks em memória)

## Objetivo

Verificar, de forma automatizada e repetível, que respostas de uma API REST
respeitam o contrato esperado: status HTTP, estrutura/tipos dos campos,
regras simples (e-mail, não vazio) e comportamento em erro (404, 500,
timeout), sem depender da disponibilidade de um serviço externo.

## Escopo

**Dentro:** GET/POST/PUT/DELETE, status, schema, campos obrigatórios, tipos,
objeto aninhado, e-mail, lista, `Content-Type`, tempo de resposta, corpo
não-JSON, constantes não finitas (`NaN`/`Infinity`), inteiro JSON acima do
limite defensivo de 1.000 dígitos, query string no mock,
vazamento de erro interno, timeout e falha de conexão simulados.

**Fora:** autenticação/autorização, carga/performance real, testes de UI,
validação completa de JSON Schema e qualquer sistema produtivo.

## Estratégia

- **Mock de transporte** (`MockTransport`): rotas registradas por
  caminho+query (ordem dos parâmetros não importa; query diferente é rota
  diferente) devolvem respostas/exceções controladas e registram cada
  chamada para conferência de método, URL, query, headers, payload e timeout.
- **Validadores reutilizáveis** com mensagens no formato de relatório de
  defeito (campo, esperado, recebido).
- **Smoke manual separado** contra a API pública, fora da suíte, para não
  transformar instabilidade de rede em falso defeito.

## Matriz de casos (automatizados)

| ID | Cenário | Tipo | Resultado esperado |
|----|---------|------|--------------------|
| CT-01 | GET /posts/1 válido | Positivo/Contrato | 200, JSON, schema do post, id=1, tempo ok |
| CT-02 | GET /posts (lista) | Positivo | 200, lista com itens válidos |
| CT-03 | GET /users/1 | Contrato | 200, e-mail válido, endereço aninhado completo |
| CT-04 | POST /posts | Positivo | 201, recurso criado ecoa payload, envio conferido no mock |
| CT-05 | PUT /posts/1 | Positivo | 200, título atualizado |
| CT-06 | DELETE /posts/1 | Positivo | 200 |
| CT-07 | URL base + timeout | Cliente | URL montada corretamente, timeout aplicado |
| PY-CT-08 | GET /posts/9999 | Negativo | 404, corpo vazio |
| CT-09 | GET /rota-inexistente | Negativo/Segurança | 404, sem vazamento interno |
| CT-10 | Erro 500 genérico | Negativo | 500, corpo padronizado, sem stack trace |
| CT-11 | Erro 500 com stack trace | Segurança | Validador detecta vazamento |
| CT-12 | Timeout simulado | Robustez | `ApiTimeoutError` com mensagem clara |
| CT-13 | Falha de conexão simulada | Robustez | `ApiConnectionError` |
| CT-14 | Corpo não-JSON / Content-Type errado | Contrato | `InvalidJsonError` / falha de contrato |
| CT-15 | Resposta lenta | Performance (limite) | Falha ao exceder o limite configurado |
| CT-16 | Campo obrigatório ausente | Contrato | Falha nomeando o campo |
| CT-17 | Tipo errado (`id` como texto) | Contrato | Falha com esperado/recebido |
| CT-18 | `bool` no lugar de `int` | Contrato | Rejeitado (true ≠ 1) |
| CT-19 | Título vazio | Regra | Rejeitado |
| CT-20 | ID divergente do esperado | Regra | Rejeitado |
| CT-21 | E-mail inválido | Regra | Rejeitado; e-mail válido aceito |
| CT-22 | Endereço aninhado incompleto | Contrato | Falha nomeando `city` |
| CT-23 | Lista vazia / item inválido | Contrato | Falha com índice do item |
| CT-24 | Schema genérico reutilizável | Unidade | Aceita válido, rejeita tipo errado |
| CT-25 | Status inesperado | Diagnóstico | Mensagem traz esperado/recebido e corpo |
| CT-26 | Mock distingue query string | Mock/Contrato | `?userId=1` casa; `?userId=2` e rota sem query + query retornam 404 |
| CT-27 | Query com parâmetros fora de ordem | Mock | Mesmos pares (incl. repetidos) em outra ordem casam a rota |
| CT-28 | JSON com `NaN`/`Infinity`/`-Infinity`/`1e999` | Contrato | `InvalidJsonError` (JSON estrito, sem constantes não finitas) |
| CT-29 | JSON com números finitos | Contrato | Inteiro, decimal e notação científica válidos são aceitos |
| CT-30 | JSON com inteiro de 5.000 dígitos | Robustez | `InvalidJsonError` controlado, sem vazar `ValueError` do Python |
| CT-31 | JSON com inteiro grande razoável (100 dígitos) | Contrato | Aceito sem perda, positivo e negativo, dentro do limite de 1.000 dígitos |

## Critérios de aceite da suíte

- Todos os 31 testes passam com `python -m unittest discover -s tests -v`.
- Nenhum teste unitário acessa a rede (determinístico, roda offline).
- Falhas de contrato produzem mensagem acionável, reaproveitável em
  relatório de defeito.

## Riscos e limitações

- Mock prova o contrato esperado, não o comportamento real de um servidor;
  por isso existe o smoke manual contra a API pública.
- A API de estudos não tem autenticação, paginação real nem erros
  padronizados; esses cenários entrariam ao testar uma API SaaS real.
