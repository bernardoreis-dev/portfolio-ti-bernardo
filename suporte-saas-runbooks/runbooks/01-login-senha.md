# Runbook 01 — Login, senha e acesso

**Uso:** N1 de suporte SaaS/Service Desk. Nunca peça a senha, código MFA ou token do usuário.

## Sintomas comuns
- Senha recusada, usuário/conta bloqueada ou “acesso negado”.
- MFA não chega, relógio do autenticador divergente ou novo aparelho.
- Usuário entra, mas não vê menu, módulo ou permissão esperada.

## Perguntas de diagnóstico
1. Qual é o e-mail/usuário usado e qual mensagem aparece, literalmente?
2. O problema é só com esse usuário ou com a equipe inteira?
3. Houve troca recente de senha, aparelho, cargo ou permissão?
4. O acesso funciona em janela anônima/outro navegador ou rede?
5. Qual módulo/ação está bloqueada e quem aprovou esse acesso?

## Passos seguros
1. Confirmar identidade pelo processo oficial da empresa antes de resetar ou desbloquear.
2. Orientar o usuário a usar “esqueci minha senha” no endereço oficial; não enviar senha por chat/e-mail.
3. Verificar Caps Lock, layout do teclado, domínio/ambiente correto e expiração do link de redefinição.
4. Limpar apenas cookies/cache do site afetado ou testar janela anônima; não apagar dados do navegador sem avisar.
5. Para MFA, conferir horário automático do aparelho e orientar o fluxo oficial de troca de dispositivo.
6. Para permissão, comparar função/grupo do usuário com o aprovado pelo gestor; N1 não concede acesso fora do fluxo.

## Evidências a coletar
- Horário, ambiente/URL, navegador e sistema operacional.
- Print da mensagem de erro sem senha/código e sem dados pessoais desnecessários.
- Usuário afetado, módulo/ação tentada e se outros usuários reproduzem.
- Resultado dos testes: janela anônima, outro navegador/rede e redefinição oficial.

## Critério de escalonamento
- Vários usuários bloqueados, suspeita de invasão, MFA comprometido ou acesso indevido a dados.
- Reset/desbloqueio oficial falha repetidamente ou permissão aprovada não é aplicada.
- Escalar para N2/Identidade ou Segurança com evidências e validações já feitas.

## Resposta-modelo ao usuário
> Obrigado pelo relato. Por segurança, não envie sua senha nem código de autenticação aqui. Confirme, por favor, a mensagem exata da tela e se o problema acontece só com seu usuário. Enquanto isso, tente o link oficial de redefinição de senha e o acesso em janela anônima. Com essas informações, eu sigo a tratativa ou escalo com as evidências.
