# Runbook 07 — E-mail: envio, recebimento e mensagem suspeita

## Sintomas comuns
- Não envia, não recebe, caixa de entrada parada ou mensagens atrasadas.
- Erro de autenticação, cota cheia, anexo recusado ou mensagem devolvida (bounce).
- E-mail suspeito, link clicado, anexo aberto ou pedido de senha/código.

## Primeiro: separar incidente de segurança
Se a pessoa clicou em link, abriu anexo, digitou senha/código ou aprovou MFA que não reconhece:
1. Não pedir senha, código ou token no chamado.
2. Orientar a não clicar de novo e não apagar a mensagem antes da análise, salvo orientação da Segurança.
3. Escalar imediatamente para Segurança da Informação + N2.
4. Registrar horário aproximado, remetente, assunto, ação realizada e se houve digitação de credencial — sem registrar a credencial.
5. A troca de senha, revogação de sessões e bloqueio devem seguir o procedimento oficial da empresa.

## Perguntas de diagnóstico
- É só um usuário, uma equipe ou a empresa inteira?
- Falha ao enviar, receber ou os dois?
- Webmail funciona? E no aplicativo/desktop/celular?
- Há mensagem de erro ou bounce? Qual código/texto exato?
- Começou quando? Houve troca de senha, MFA, aparelho ou rede?
- A caixa está perto do limite de armazenamento?
- O problema é com qualquer destinatário/remetente ou só um domínio?
- Anexo tem tamanho/tipo bloqueado? A mensagem caiu em spam/quarentena?

## Passos seguros de N1
1. Confirmar conexão e testar webmail em janela anônima, sem salvar senha.
2. Verificar cota, spam, lixo, regras/filtros e encaminhamentos desconhecidos.
3. Conferir endereço digitado, domínio e bounce completo.
4. Testar envio simples sem anexo e recebimento de remetente conhecido.
5. No cliente desktop, verificar conta conectada, modo offline e fila de saída.
6. Não desativar antivírus, MFA ou proteções para “testar”.
7. Não alterar registros DNS (MX/SPF/DKIM/DMARC) no N1; coletar evidência e escalar.

## Evidências a coletar
- Print do erro sem dados sensíveis desnecessários.
- Bounce completo/código SMTP, horário, remetente e destinatário.
- Escopo: usuário/equipe/empresa; webmail versus cliente.
- Testes já feitos e resultado de cada um.
- Em suspeita de phishing: cabeçalhos/arquivo original conforme procedimento da Segurança.

## Escalar quando
- Clique/credencial em phishing, regra de encaminhamento desconhecida ou login estranho.
- Empresa/equipe inteira sem e-mail.
- Bounce indica bloqueio de domínio/IP, falha de autenticação do domínio ou fila parada.
- Suspeita de caixa comprometida, envio em massa não reconhecido ou vazamento.

## Resposta-modelo
> Vou registrar e priorizar pelo impacto. Para não expor sua conta, não envie senha nem código por aqui. Você consegue me passar o texto/código do erro, desde quando acontece e se o webmail funciona? Se você clicou em link ou digitou a senha em página suspeita, me avise agora para eu escalar para Segurança imediatamente.
