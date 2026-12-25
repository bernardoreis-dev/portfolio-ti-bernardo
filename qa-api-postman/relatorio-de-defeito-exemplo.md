# Observação de melhoria — exemplo de treino (não é defeito confirmado)

**Título:** Avaliar corpo padronizado de erro para recurso inexistente  
**Classificação:** Observação / sugestão de melhoria  
**Severidade:** Não aplicável enquanto não houver requisito violado  
**Prioridade:** Baixa, se o produto decidir padronizar erros  
**Ambiente:** API pública JSONPlaceholder, endpoint `GET /posts/9999`

## Contexto

Este documento corrige uma classificação comum em QA júnior: comportamento diferente do desejado não é automaticamente defeito. Para abrir defeito, é preciso apontar um requisito, contrato, critério de aceite ou comportamento previamente acordado que tenha sido violado.

Na API pública usada neste estudo, não foi localizado requisito dizendo que respostas `404` devem trazer código e mensagem no corpo. Portanto, o retorno abaixo é uma **observação de melhoria de contrato**, não um defeito confirmado.

## Passos para reproduzir a observação

1. Enviar `GET https://jsonplaceholder.typicode.com/posts/9999`.
2. Observar o status HTTP e o corpo da resposta.

## Resultado observado

Status `404`, com corpo `{}` e sem código ou mensagem de erro para o consumidor da API.

## Por que isso não basta para chamar de defeito

- O status `404` é coerente com recurso inexistente.
- Não há, neste projeto, requisito aprovado exigindo um formato específico para o corpo do erro.
- Sem esse requisito, afirmar “resultado esperado” seria inventar uma regra do produto.

## Sugestão de melhoria

Se a equipe responsável pela API quiser facilitar diagnóstico e mensagens ao usuário, pode padronizar erros, por exemplo:

```json
{
  "error": "RESOURCE_NOT_FOUND",
  "message": "Post não encontrado"
}
```

Benefícios possíveis: clientes conseguem distinguir tipos de erro sem depender só do status; suporte recebe relatos mais claros; testes de contrato ficam mais objetivos.

## Como viraria defeito de verdade

Suponha que exista este requisito aprovado:

> “Toda resposta 404 da API deve retornar JSON com `error` e `message`, sendo `error = RESOURCE_NOT_FOUND` para recurso inexistente.”

Nesse cenário, o mesmo comportamento passaria a ser defeito, porque haveria divergência verificável:

- **Requisito:** corpo 404 com `error` e `message`.
- **Resultado atual:** status `404` e corpo `{}`.
- **Resultado esperado:** status `404` e corpo `{"error":"RESOURCE_NOT_FOUND","message":"Post não encontrado"}`.
- **Evidência necessária:** requisição, resposta completa, data/hora, ambiente e link ou trecho do requisito.
- **Impacto a avaliar:** consumidores que dependem de `error`/`message` podem falhar no tratamento ou exibir mensagem genérica.

Sem esse requisito, o registro correto continua sendo observação/sugestão.

## Evidência disponível neste projeto

A requisição de recurso inexistente está na coleção Postman (`GET /posts/9999`). Ela prova o comportamento observado na API pública de estudo, mas não prova violação de requisito.

> Observação: documento de portfólio/treino. Não é defeito de sistema produtivo e não deve ser apresentado como bug encontrado em empresa.
