# Runbook 06 — PDV/caixa e venda interrompida

**Uso:** proteger a operação e os dados fiscais/financeiros. Não cancele, estorne ou reemita sem processo oficial.

## Sintomas comuns
- PDV não abre, trava, não lê código de barras ou não finaliza a venda.
- Pin pad/TEF não responde, pagamento aprovado não baixa ou cupom não emite.
- Um caixa afetado ou todos os caixas/loja sem vender.

## Perguntas de diagnóstico
1. Qual loja, número do caixa/PDV e desde que horas ocorre?
2. É um caixa ou todos? Há fila/clientes aguardando e caixa alternativo?
3. Qual etapa falha: abertura, leitura, pagamento, emissão fiscal ou fechamento?
4. Qual mensagem/código aparece e houve queda de energia/rede?
5. Existe pagamento aprovado, venda pendente ou cupom parcialmente emitido?

## Passos seguros
1. Priorizar atendimento: direcionar clientes a caixa funcional e acionar responsável da loja se houver fila.
2. Registrar horário, operador, PDV e etapa exata antes de fechar/reabrir qualquer tela.
3. Conferir cabos/energia de leitor, impressora fiscal e pin pad; testar periférico em venda de teste somente se permitido.
4. Verificar rede do PDV e status do serviço/TEF pelos painéis oficiais.
5. Reiniciar aplicação/estação apenas com autorização e depois de confirmar que não há transação em andamento.
6. Não repetir cobrança, cancelar cupom ou ajustar estoque/caixa manualmente fora do fluxo fiscal/financeiro aprovado.

## Evidências a coletar
- Loja, PDV, operador, horário, etapa, mensagem/código e escopo afetado.
- Número da venda/transação/NSU quando permitido, sem número completo de cartão ou senha.
- Foto da tela/periférico sem dados do cliente e resultado dos testes de rede/periféricos.
- Impacto operacional: fila, caixas disponíveis, workaround e pagamentos pendentes.

## Critério de escalonamento
- Todos os caixas parados, loja sem vender, TEF/fiscal indisponível ou divergência de pagamento.
- Pagamento aprovado não conciliado, cupom inconsistente ou suspeita de fraude.
- Escalar imediatamente para N2/Operação-PDV, fiscal/financeiro ou TEF conforme o caso, com IDs e evidências.

## Resposta-modelo ao usuário
> Entendi, vamos proteger a operação primeiro: se houver outro caixa funcionando, direcione a fila para ele e avise o responsável da loja. Me informe número do PDV, etapa em que travou e mensagem exata. Não repita a cobrança nem cancele o cupom por enquanto, para não duplicar pagamento. Com esses dados eu aciono a fila de PDV/TEF se necessário.
