# Relatório de defeito — exemplo de treino

**Título:** API retorna corpo vazio sem mensagem padronizada para post inexistente  
**Severidade:** Baixa  
**Prioridade:** Baixa  
**Ambiente:** API pública JSONPlaceholder, endpoint `GET /posts/9999`

## Passos para reproduzir
1. Enviar `GET https://jsonplaceholder.typicode.com/posts/9999`.
2. Observar status e corpo da resposta.

## Resultado atual
Status `404`, com corpo `{}` e sem código/mensagem de erro para o consumidor da API.

## Resultado esperado
Status `404` acompanhado de corpo padronizado, por exemplo:
```json
{"error":"RESOURCE_NOT_FOUND","message":"Post não encontrado"}
```

## Impacto
Clientes da API precisam tratar ausência de mensagem e podem exibir erro genérico ao usuário.

## Evidência
Requisição e resposta registradas na coleção Postman do projeto.

> Observação: este é um relatório-modelo de portfólio, baseado no comportamento público da API de estudos; não é defeito de sistema produtivo.
