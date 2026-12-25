# Roteiro de sessão GLPI — 45 a 60 minutos

> **Status: EXECUTADO em 25/12/2026** (resultado em `EVIDENCIAS.md`; abaixo, o roteiro usado). Este roteiro pressupõe Docker Desktop já instalado e imagens já baixadas. Se for a primeira instalação/download, faça isso antes e não force os três chamados no mesmo bloco.

## Regra da sessão

Um chamado por vez. Em cada um: ler o relato, prever o teste, executar, registrar resultado, decidir solução ou escalonamento e validar. Se travar por mais de 5 minutos num menu, anote a dúvida e siga para o registro do chamado; perfeição de configuração não é o objetivo.

## Minuto a minuto

### 0–5 min — Subir e proteger

- Abrir Docker Desktop e confirmar engine em execução.
- Na pasta do laboratório, rodar `docker compose up -d` e `docker compose ps`.
- Abrir `http://127.0.0.1:8080`.
- Confirmar versão do GLPI e registrar no checklist.
- Se for primeiro acesso, trocar/desativar contas padrão antes de qualquer chamado.

**Saída esperada:** GLPI local aberto, sem exposição de rede e sem conta padrão esquecida.

### 5–12 min — Configuração mínima

- Criar/conferir usuários fictícios `usuario.lab` e `tecnico.n1`.
- Criar/conferir grupo `Suporte N1`.
- Criar/conferir categorias: Acesso e senha; Impressora e spooler; Rede e DNS; Software; Hardware; E-mail; Segurança da informação.
- Conferir prioridades P1–P4 e, se for rápido, SLA de laboratório.
- Tirar um print limpo da tela inicial ou da lista de categorias.

**Saída esperada:** estrutura mínima para classificar sem cair em “Outros”.

### 12–25 min — Chamado 1: spooler

- Abrir `chamados/01-spooler-impressao.md`.
- Criar o chamado com relato fictício, categoria, impacto, urgência e prioridade.
- Antes de qualquer comando, escrever a previsão: “se o spooler estiver parado, `Get-Service Spooler` mostra `Stopped`”.
- Executar a coleta segura, registrar evidência e aplicar apenas a ação prevista no cenário controlado.
- Validar com uma página de teste fictícia/controlada e fechar com causa, solução e prevenção.

**Saída esperada:** chamado fechado com antes/depois e KB curta.

### 25–38 min — Chamado 2: DNS

- Abrir `chamados/02-dns-nao-resolve.md`.
- Criar o chamado e separar sintoma: “site não abre” não é diagnóstico.
- Prever resultados de `ipconfig /all`, `nslookup` de nome válido e `nslookup` de nome fictício.
- Executar comandos de leitura, comparar e registrar qual hipótese foi descartada.
- Não trocar DNS do computador só para “ver se vai”. Se a causa simulada for configuração, documente a correção aprovada ou escalone.

**Saída esperada:** evidência mostrando diferença entre conectividade, resolução de nome e nome inexistente.

### 38–48 min — Chamado 3: conta bloqueada

- Abrir `chamados/03-conta-bloqueada-senha.md`.
- Criar o chamado sem senha real e sem dado pessoal.
- Fazer perguntas de triagem: mensagem exata, desde quando, trocou senha, outro dispositivo tentando logar, Caps Lock/teclado, suspeita de phishing.
- Registrar decisão: desbloquear/resetar pelo procedimento fictício autorizado ou escalonar para Segurança se houver sinal de ataque.
- Validar login com o solicitante fictício e orientar troca segura de senha/MFA quando aplicável.

**Saída esperada:** chamado fechado sem pedir senha ao usuário e com critério de escalonamento claro.

### 48–55 min — Evidências e KB

- Revisar os três chamados: título claro, categoria, prioridade, acompanhamento, solução e validação.
- Nomear evidências pelo padrão do `modelo-evidencia.md`.
- Criar ou vincular um artigo curto de KB para cada caso.
- Apagar/recortar qualquer dado desnecessário dos prints.

**Saída esperada:** três chamados que outra pessoa consegue auditar sem perguntar “o que você fez?”.

### 55–60 min — Defesa oral e desligamento

Sem ler, responder em voz alta:

1. Qual a diferença entre impacto e urgência?
2. Por que “site não abre” não prova que o DNS caiu?
3. Quando conta bloqueada vira caso de Segurança?
4. O que você fez no laboratório e o que **não** fez em produção?

Depois, parar o laboratório:

```powershell
docker compose down
```

**Saída esperada:** sessão encerrada, volumes preservados e checklist preenchido com o que realmente aconteceu.

## Se algo der errado

- **Docker não sobe:** pare, registre erro e não instale XAMPP no impulso.
- **Porta 8080 ocupada:** identifique o processo/serviço antes de trocar a porta; se trocar, mantenha `127.0.0.1` e registre a nova porta.
- **GLPI pede instalação:** confira `.env` e logs; host do banco no Compose é `db`.
- **Menu diferente do roteiro:** anote o caminho real da sua versão. Não invente que clicou onde não clicou.
- **Tempo acabou no chamado 2:** feche o registro do que foi feito e marque o restante como pendente. Não declare os três concluídos.
