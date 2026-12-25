# Evidências da execução — Laboratório GLPI de suporte N1

Execução em **25/12/2026**, no computador pessoal de Bernardo, com dados fictícios e assistência de IA no método de estudo (gerar roteiro/checklist, executar, testar e explicar). Isto é **evidência de estudo prático**, não experiência profissional em service desk.

## Ambiente verificado

- GLPI **12.0.3**, imagem oficial `glpi/glpi`, MySQL em container separado sem porta publicada no Windows.
- Docker Desktop **4.103.0** com backend WSL 2; Docker Compose **v5.8.1**.
- GLPI publicado somente em `127.0.0.1:8080`; banco acessível só pela rede interna do Compose.
- Senha do banco gerada e guardada apenas no `.env` local, nunca publicada.
- Administrador próprio criado e testado; contas padrão `glpi`, `tech`, `normal` e `post-only` desativadas; dados de demonstração desligados.
- Estrutura fictícia: grupo/fila **Suporte N1**; categorias **Impressora e spooler**, **Rede e DNS** e **Acesso e senha**; solicitante fictícia com perfil Self-Service na entidade raiz.
- As metas de SLA foram escritas nos chamados como alvo de laboratório; nenhum objeto formal de SLA foi configurado no GLPI.

## Chamado 1 — Impressora não imprime, trabalho fica na fila

- Incidente, categoria Impressora e spooler, urgência/impacto/prioridade médios.
- Diagnóstico real na estação: serviço **Spooler `Stopped` + `Disabled`**; `Get-Printer` falhava ao alcançar o spooler (HRESULT `0x800706ba`). Causa: otimização anterior do Windows havia desativado impressão.
- Correção temporária autorizada: StartType `Disabled → Manual`, serviço iniciado (`Running`), ainda sem nenhuma impressora instalada, mas com driver Microsoft Print To PDF presente.
- Validação: impressora temporária fictícia `IMP-LAB-01` em `PORTPROMPT:` com esse driver; trabalho de teste gerou PDF de **43.638 bytes** e a fila ficou vazia.
- Follow-up, solução e artigo de KB registrados; chamado **fechado** após aprovação simulada da solicitante fictícia. Bernardo relatou o rollback para o estado original depois do fechamento (saída do rollback não foi guardada como evidência).
- Limite: impressora virtual, não física; não prova driver, rede, papel/toner nem servidor de impressão.

**Defesa:** `Stopped` é estar desligado agora; `Disabled` bloqueia a inicialização. É preciso mudar o StartType para Manual/Automatic antes de iniciar — por isso `Disabled` aponta configuração intencional, não só uma queda do serviço.

## Chamado 2 — Sistema não abre pelo nome, responde por IP (suspeita DNS)

- Incidente, categoria Rede e DNS, urgência/impacto/prioridade médios.
- Diagnóstico somente leitura: **Dnscache `Running`/`Automatic`**; resolvedor configurado e resolvedor público conhecido (`1.1.1.1`) retornaram os mesmos IPs para `example.com`.
- Controle negativo: nome inexistente retornou corretamente `NAME_ERROR`.
- `Test-NetConnection example.com -Port 443` resolveu e conectou (`TcpTestSucceeded=True`).
- Conclusão honesta: **falha geral de DNS não reproduzida** na estação de laboratório. Nenhuma alteração foi feita — sem flush de cache, sem troca de DNS, sem editar hosts — porque a evidência não justificava.
- Follow-up, solução/runbook e artigo de KB registrados; chamado **fechado** após aprovação simulada.
- Limite: o nome interno fictício não pôde ser testado; em ambiente real seria preciso testar o FQDN interno na estação afetada e em outra, checar VPN, sufixo de busca e hosts antes de mudar configuração.

**Defesa:** nome real resolvendo e nome inventado falhando mostra o resolvedor distinguindo o que existe do que não existe. Se o nome inventado também retornasse IP, a suspeita seria DNS respondendo para qualquer nome (curinga, portal cativo, redirecionamento, proxy ou sufixo) — não prova de invasão.

## Chamado 3 — Conta bloqueada após troca de senha

- Incidente, categoria Acesso e senha, urgência/prioridade altas, impacto médio.
- Abrir o cadastro da conta fictícia exigiu **reautenticação** do administrador no GLPI.
- Conta verificada: ativa, sem validade vencida, entidade raiz, uma autorização Self-Service, autenticação na base interna do GLPI. A aba de segurança sozinha não comprovava estado de MFA, e isso foi registrado sem inventar conclusão.
- `net accounts` na estação mostrou política **local** do Windows (limiar 10, duração 10 min, janela 10 min) — registrado explicitamente como política local, **não** como política de AD/IdP/sistema da usuária.
- Validação controlada: login da conta fictícia abriu o Helpdesk Self-Service. **Nenhum reset foi executado**, porque a conta estava ativa e autenticando; desbloqueio real em AD/IdP não foi simulado como feito.
- Solução/runbook e artigo de KB registrados; chamado **fechado** após aprovação simulada.
- Limite: sem AD/IdP real, sem validação de identidade real e sem origem real de tentativas falhas.

**Defesa:** suporte não pede nem aceita a senha atual da usuária — chamado fica salvo e pode ser visto por outras pessoas, e o console administrativo permite desbloquear/resetar sem conhecer a senha. Oferecer a senha não a compromete; enviá-la, sim — nesse caso, reset obrigatório e revogação de sessões.

## O que este laboratório prova e o que não prova

Prova prática de: subir GLPI local com Docker de forma restrita a localhost, tratar contas padrão, montar fila/categorias/usuário fictício, triar por impacto/urgência/prioridade, diagnosticar com comandos de leitura antes de alterar, corrigir com autorização e rollback, **não alterar** quando a evidência não justifica, registrar follow-up/solução/KB e fechar com validação.

Não prova: atendimento a usuários reais, SLA contratual, impressora física/servidor de impressão, DNS interno corporativo, AD/IdP/MFA reais, nem experiência profissional formal. As explicações de defesa foram treinadas com andaime na primeira vez e devem ser revisadas até saírem sem ajuda.
