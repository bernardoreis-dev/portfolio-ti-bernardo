# Runbook 04 — Impressora e etiquetas

**Uso:** diagnóstico N1 de impressora local/rede, fila e etiquetas.

## Sintomas comuns
- Documento fica na fila, sai em branco, cortado ou na impressora errada.
- Erro de papel atolado, offline, toner ou tampa aberta sem causa visível.
- Etiqueta desalinhada, código de barras ilegível ou tamanho incorreto.

## Perguntas de diagnóstico
1. Qual impressora/modelo, local e tipo de conexão: USB, rede ou compartilhada?
2. O erro aparece no equipamento, no computador ou dentro do sistema?
3. Afeta um usuário/estação ou todos que usam essa impressora?
4. Houve troca de papel/etiqueta, toner, cabo, IP ou driver?
5. A página de teste do sistema operacional imprime?

## Passos seguros
1. Conferir energia, cabos, papel/etiqueta, tampa, toner e mensagens no painel.
2. Confirmar impressora padrão, tamanho/orientação do papel e fila correta.
3. Pausar novos envios, cancelar apenas trabalhos presos do usuário e testar página simples.
4. Reiniciar a impressora pelo botão oficial e aguardar inicialização completa.
5. Em rede, confirmar se o IP/nome responde e se outra estação imprime.
6. Reinstalar driver ou limpar spooler somente com procedimento autorizado e avisando que a fila pode ser apagada.

## Evidências a coletar
- Modelo, número de série/patrimônio se permitido, local, conexão e IP/hostname.
- Foto/print do erro e da etiqueta/documento de teste sem dados de clientes.
- Resultado da página de teste, escopo afetado e mudanças recentes.
- Horário, estação/usuário e trabalhos presos na fila.

## Critério de escalonamento
- Falha mecânica, erro persistente após testes básicos ou impressora crítica de expedição/caixa parada.
- Problema de rede/driver afeta vários usuários ou exige acesso administrativo.
- Escalar para N2/Infraestrutura ou assistência autorizada com modelo, evidências e testes.

## Resposta-modelo ao usuário
> Vamos separar se é impressora, computador ou sistema. Qual modelo é e qual mensagem aparece no painel? Consegue imprimir uma página de teste pelo computador? Por favor, não envie documento com dados de cliente; uma foto do erro ou de uma etiqueta de teste já ajuda. Com isso eu oriento o próximo passo ou escalo.
