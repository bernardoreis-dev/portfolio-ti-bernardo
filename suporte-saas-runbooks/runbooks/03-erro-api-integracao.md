# Runbook 03 — Erro de API ou integração

**Uso:** coletar evidência técnica suficiente para N2 sem expor segredos.

## Sintomas comuns
- HTTP 400/401/403/404/409/422/500/502/503, timeout ou webhook não entregue.
- Pedidos/registros param de sincronizar ou chegam duplicados/incompletos.
- Falha começou após troca de token, certificado, URL ou versão.

## Perguntas de diagnóstico
1. Qual integração, endpoint/operação e ambiente estão falhando?
2. Qual status HTTP e mensagem retornada, sem token/chave no print?
3. Desde quando ocorre e qual foi o último sucesso conhecido?
4. Afeta todos os registros ou um caso específico? Há ID do pedido/evento?
5. Houve mudança recente de credencial, IP liberado, certificado ou payload?

## Passos seguros
1. Confirmar status da plataforma e se há incidente/manutenção conhecida.
2. Validar URL/ambiente, método, cabeçalhos obrigatórios e formato do payload em ambiente de teste quando existir.
3. Interpretar a classe do erro: 4xx costuma indicar requisição/autenticação/permissão; 5xx/timeout exige investigação do serviço.
4. Verificar expiração/rotação de token pelo painel oficial; nunca pedir o segredo ao cliente.
5. Reprocessar um único evento de teste ou registro não crítico somente se houver função oficial e risco de duplicidade avaliado.
6. Não repetir POST em massa nem alterar payload de produção sem orientação do N2.

## Evidências a coletar
- Data/hora com fuso, ambiente, endpoint sem query sensível, método e status HTTP.
- Correlation/request ID, ID do registro e mensagem de erro literal.
- Payload de exemplo anonimizado, removendo token, senha, CPF/CNPJ e dados pessoais.
- Último sucesso, volume afetado, mudanças recentes e testes já realizados.

## Critério de escalonamento
- HTTP 5xx/timeout recorrente, fila parada, duplicidade financeira ou impacto em vários clientes.
- Erro de autenticação persiste após rotação oficial ou há suspeita de credencial vazada.
- Escalar para N2/Integrações ou Engenharia com IDs, horários e payload anonimizado.

## Resposta-modelo ao usuário
> Para investigar sem expor credenciais, não envie token ou chave aqui. Pode me passar o horário da falha, o endpoint/operação, o status HTTP e o ID do registro ou da requisição? Também preciso saber qual foi a última sincronização com sucesso. Com essas evidências eu valido o básico e escalo para integrações se for erro do serviço.
