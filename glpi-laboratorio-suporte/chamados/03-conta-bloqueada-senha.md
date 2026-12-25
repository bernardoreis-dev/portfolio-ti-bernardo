# Chamado 03 — Conta bloqueada / senha

> **Cenário fictício executado em laboratório em 25/12/2026** (resultado em `../EVIDENCIAS.md`; abaixo, o roteiro usado). Nunca peça, receba, anote ou teste a senha do usuário. Em empresa real, desbloqueio e reset seguem procedimento de identidade e autorização; sem esse procedimento, escalone.

## Relato do usuário

**Solicitante fictício:** Usuário Lab — Operações  
**Conta fictícia:** `usuario.lab`

> “Fui entrar no sistema às 08:40 e apareceu que minha conta está bloqueada. Ontem troquei a senha no computador, mas no celular continuou pedindo login. Não cliquei em link estranho que eu lembre. Estou sem conseguir começar o trabalho.”

## Triagem

- **Categoria:** Acesso e senha
- **Tipo:** Incidente
- **Impacto:** 2 — um usuário sem trabalhar; sobe se for conta de serviço, equipe inteira ou processo crítico.
- **Urgência:** 3 — usuário parado no início do trabalho, sem workaround seguro com a própria conta.
- **Prioridade sugerida:** P2 — Alta pela combinação de parada imediata e risco de segurança se houver tentativas indevidas. Se for apenas senha esquecida sem bloqueio e com canal oficial de reset, pode ser P3.
- **Fila:** Suporte N1; Segurança da Informação se houver sinal de ataque/phishing.
- **SLA de laboratório:** primeira resposta em até 1 h; solução alvo em até 8 h.

## Perguntas N1

1. Qual é a mensagem exata: conta bloqueada, senha incorreta, senha expirada ou MFA?
2. Desde que horas? Quantas tentativas você fez depois do bloqueio?
3. Você trocou a senha recentemente? Em quais dispositivos/apps a conta também está conectada?
4. Celular, tablet, e-mail, VPN ou Wi-Fi podem estar tentando logar com senha antiga?
5. Caps Lock, teclado/idioma ou gerenciador de senhas podem ter preenchido senha antiga?
6. Você recebeu e-mail/mensagem pedindo para clicar e “confirmar senha”? Clicou ou digitou algo?
7. Alguém mais usa esta conta? Conta compartilhada é problema de processo/segurança, não solução.
8. Você tem canal oficial de reset/MFA disponível?
9. O bloqueio é no Windows, e-mail, VPN ou sistema específico?

Não pergunte “qual é sua senha?”, “me passa o código do MFA” ou “manda print da tela com a senha”. Código de MFA também não se compartilha.

## Reprodução segura

Não tente logar como o usuário e não force novas tentativas para “ver se bloqueia mais”. Reprodução aqui é confirmar o estado pelo canal administrativo autorizado ou pelo relato/mensagem:

1. Registrar mensagem exata, sistema, horário e conta fictícia.
2. Confirmar se o estado é bloqueio, expiração ou senha incorreta.
3. Identificar dispositivos/apps com credencial antiga no cenário.
4. Verificar se há sinal de phishing/tentativas desconhecidas.

No laboratório GLPI, o “desbloqueio” pode ser simulado no usuário fictício do próprio GLPI ou apenas registrado como ação fictícia. Deixe claro no chamado o que foi ação real no laboratório e o que seria procedimento em Active Directory/sistema corporativo.

## Evidências e comandos seguros

Comandos de leitura no Windows local podem ajudar a identificar contexto, mas não desbloqueiam conta corporativa:

```powershell
whoami
hostname
Get-Date
```

Use apenas se forem relevantes e recorte qualquer nome pessoal. Para conta local de laboratório, um administrador pode consultar usuários locais, mas isso **não** representa Active Directory nem deve ser usado para mexer em conta real sem autorização:

```powershell
Get-LocalUser
```

Não rode comando de desbloqueio/reset em conta real a partir deste roteiro. Em ambiente corporativo, a ferramenta correta pode ser AD, provedor de identidade, console do sistema ou fluxo oficial de reset — cada um com permissão e auditoria próprias.

Evidências mínimas:

- mensagem exata e horário;
- sistema afetado e conta fictícia;
- respostas sobre troca recente de senha e dispositivos;
- ausência ou presença de sinal de phishing;
- decisão: reset/desbloqueio autorizado ou escalonamento;
- validação de login pelo próprio solicitante fictício, sem mostrar senha.

## Hipóteses

| Hipótese | Sinais | Conduta N1 |
|---|---|---|
| Senha antiga em celular/app | Trocou senha e outro dispositivo pede login repetidamente | Orientar atualizar credencial nos dispositivos após desbloqueio; monitorar novo bloqueio |
| Erro de digitação/Caps Lock | Poucas tentativas, mensagem de senha incorreta | Orientar conferir teclado e usar canal oficial; não testar senha pelo usuário |
| Senha expirada | Mensagem de expiração | Fluxo oficial de troca, com senha forte e MFA |
| Bloqueio por tentativas | Mensagem de conta bloqueada após erros | Validar identidade, desbloquear pelo procedimento e investigar origem das tentativas |
| Phishing/ataque | Link estranho, MFA inesperado, tentativas que o usuário não reconhece | Não só desbloquear; escalonar para Segurança e preservar evidências |
| Conta desativada/permissão removida | Mensagem de conta desabilitada ou acesso negado após login | Escalonar para responsável pelo acesso; N1 não concede permissão sem aprovação |

## Solução / workaround

### Caminho normal no laboratório

1. Confirmar identidade do solicitante fictício pelo procedimento combinado do laboratório.
2. Confirmar que não há sinal de phishing/ataque.
3. Desbloquear ou resetar a conta fictícia pela função administrativa do ambiente de laboratório, ou registrar a simulação com clareza.
4. Orientar o solicitante a atualizar a senha nos dispositivos/apps autorizados para não bloquear de novo.
5. Pedir que ele mesmo faça login e confirme acesso. O técnico não digita nem vê a senha.
6. Reforçar MFA quando disponível e canal oficial para próximo reset.

### Se houver sinal de segurança

Escalone para Segurança da Informação antes de simplesmente desbloquear quando houver:

- clique em link de phishing e digitação de credencial;
- pedidos de MFA que o usuário não iniciou;
- tentativas em horário/local incompatível, se essa informação estiver disponível no procedimento;
- vários usuários bloqueados ao mesmo tempo;
- conta privilegiada ou de serviço afetada;
- suspeita de vazamento.

Preserve horário, mensagem, remetente/link suspeito sem clicar novamente e orientações recebidas. Não apague o e-mail suspeito antes da orientação de Segurança, salvo procedimento contrário da empresa.

### Workaround

- Usar canal oficial de autoatendimento/reset, se existir.
- Trabalhar em tarefa que não exija a conta enquanto aguarda, sem usar login de colega.
- Nunca compartilhar conta/senha como workaround.

## Validação com o usuário

> “Você conseguiu entrar com sua própria senha e chegar à tela inicial? O celular/app parou de pedir login com senha antiga? Apareceu algum pedido de MFA que você não iniciou?”

Registrar resposta e horário. Se bloquear novamente em pouco tempo, reabrir/escalonar com a nova evidência; desbloquear repetidamente sem achar a origem só esconde o problema.

## Fechamento modelo

**Causa provável:** troca recente de senha e dispositivo móvel tentando autenticar com credencial antiga, gerando bloqueio.  
**Ação:** identidade fictícia validada, ausência de sinal de phishing registrada, conta de laboratório desbloqueada/resetada pelo procedimento e usuário orientado a atualizar dispositivos.  
**Validação:** solicitante fictício fez login por conta própria e confirmou acesso; nenhum pedido de MFA inesperado.  
**Prevenção/KB:** após trocar senha, atualizar celular, e-mail, VPN e Wi-Fi; nunca compartilhar senha/código; procurar suporte se houver MFA inesperado.

Ajuste a causa ao que for realmente observado. Se não der para provar o dispositivo causador, escreva “hipótese” e o monitoramento combinado.

## KB / runbook curto

**Título:** Conta bloqueada após troca de senha — checagem N1

1. Pegar mensagem exata, sistema, horário e alcance.
2. Perguntar troca recente, dispositivos com senha antiga e sinal de phishing.
3. Nunca pedir senha ou código MFA.
4. Validar identidade pelo procedimento oficial.
5. Desbloquear/resetar somente com autorização; se houver ataque, Segurança primeiro.
6. Usuário atualiza dispositivos e valida login sozinho.
7. Se bloquear de novo, escalonar com horários e evidências.

## O que NÃO fazer

- Não pedir, anotar, fotografar ou testar senha do usuário.
- Não pedir código de MFA, token ou foto de documento fora do procedimento oficial.
- Não desbloquear conta privilegiada/de serviço sem autorização.
- Não ignorar phishing só para “voltar a trabalhar rápido”.
- Não mandar usar login de colega.
- Não resetar para senha fraca, previsível ou igual à anterior quando a política impedir.
- Não fechar sem validação do próprio usuário.
- Não afirmar que era ataque ou erro do usuário sem evidência.
