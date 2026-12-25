# QA de API REST automatizado em Python — Bernardo da Costa Reis

Evolução do projeto [QA de API com Postman](../qa-api-postman/): os mesmos
cenários de contrato, agora como **suíte automatizada em Python usando somente
a biblioteca padrão** (sem `pip install`, sem framework externo).

> **Observação honesta:** projeto de estudo/portfólio. Os testes unitários
> rodam contra **mocks em memória**; o smoke test manual usa a API pública
> JSONPlaceholder. Não é teste em sistema produtivo nem experiência
> profissional formal de QA — demonstra método, organização e fundamentos.

## O que a suíte cobre

- **Casos positivos:** GET de recurso e de lista, POST (201), PUT e DELETE.
- **Casos negativos:** recurso inexistente (404), rota inválida (404),
  erro 500 com mensagem genérica e detecção de vazamento de stack trace.
- **Contrato/schema:** campos obrigatórios, tipos (incluindo `bool` não
  aceito como `int`), objeto aninhado (`address`), título vazio, ID divergente.
- **Regras de negócio simples:** formato de e-mail, lista não vazia.
- **Robustez do cliente:** timeout simulado, falha de conexão simulada,
  corpo não-JSON, `Content-Type` errado e tempo de resposta acima do limite.
  JSON é estrito: `NaN`, `Infinity`, `-Infinity` (e overflow como `1e999`)
  levantam `InvalidJsonError`; números finitos seguem válidos. Inteiros têm
  limite defensivo documentado de **1.000 dígitos** (`MAX_JSON_INTEGER_DIGITS`):
  acima disso também é `InvalidJsonError` controlado, sem vazar o `ValueError`
  do limite interno de conversão do Python.
- **Query string no mock:** a rota inclui a query — `/posts?userId=1` e
  `/posts?userId=2` são rotas diferentes, rota sem query não casa com
  requisição com query, e a ordem dos parâmetros não importa.
- **Prova de envio:** o mock registra método, URL, caminho, query, headers,
  payload e timeout de cada chamada, e os testes conferem o que foi
  realmente enviado.

## Estrutura

```text
v2-qa-api-automatizado/
├── api_contract/
│   ├── client.py      # ApiClient + transporte injetável (urllib ou mock)
│   ├── validators.py  # status, schema/tipos, e-mail, vazamento interno etc.
│   ├── mocks.py       # MockTransport determinístico + payloads de exemplo
│   └── __init__.py
├── tests/
│   └── test_api_contract.py   # suíte unittest (sem rede)
├── scripts/
│   └── smoke_jsonplaceholder.py  # opcional, manual, acessa a API pública
├── PLANO_DE_TESTES.md
└── README.md
```

## Como rodar

Requer Python 3.10+. Nenhuma dependência externa.

```bash
# Na raiz desta pasta:
python -m unittest discover -s tests -v

# Alternativa equivalente:
python -m unittest tests.test_api_contract -v
```

Saída esperada: `Ran 31 tests`, todos `ok`, terminando com `OK`.

Smoke test manual (opcional, **acessa a internet** e não faz parte da suíte):

```bash
python scripts/smoke_jsonplaceholder.py
```

## Decisões de desenho (o que um recrutador pode perguntar)

1. **Transporte injetável** — o `ApiClient` não conhece a rede; recebe uma
   função de transporte. Nos testes entra o `MockTransport`; no smoke manual,
   o `UrllibTransport`. Resultado: testes rápidos, determinísticos e sem
   depender de internet ou da disponibilidade da API pública.
2. **4xx/5xx não viram exceção** — em teste de contrato, 404 e 500 são
   respostas que precisam ser inspecionadas (status, corpo, vazamento),
   não erros do cliente. Exceção é só para timeout/conexão/JSON inválido.
3. **Validadores com mensagem de defeito** — cada falha diz campo, esperado
   e recebido (ex.: `post.id: esperado int, recebido str ('1')`), no formato
   que iria direto para um relatório de bug.
4. **Schema declarativo reutilizável** — `assert_field_types` aceita qualquer
   schema, inclusive aninhado, então o mesmo validador serve para post,
   usuário ou um ticket de suporte SaaS.
5. **Somente biblioteca padrão** — `unittest`, `urllib`, `dataclasses`, `re`.
   A suíte roda em qualquer máquina com Python, sem ambiente virtual.

## Limitações conhecidas

- Inteiro JSON com mais de 1.000 dígitos é sintaticamente possível, mas este
  cliente o rejeita por política defensiva; uma API que realmente precise
  disso deve transportar o valor como string.
- Sem testes de autenticação/autorização (a API pública de estudos não exige).
- Sem validação completa de JSON Schema (ex.: `format`, `enum`, padrões) —
  os validadores cobrem o essencial de contrato para nível júnior.
- O smoke test depende da internet e da API pública; por isso é manual e
  separado da suíte que precisa ser confiável em CI.

## Próximos passos naturais

- Parametrizar cenários a partir de CSV/JSON (matriz de casos da v1).
- Adicionar relatório HTML/JUnit para CI.
- Cobrir paginação e cabeçalhos de cache quando a API alvo tiver.
