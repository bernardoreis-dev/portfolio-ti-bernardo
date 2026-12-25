# Checklist de execução — GLPI laboratório

> Preencher durante a execução. Item não feito fica desmarcado; não complete de memória dias depois.

## Antes de subir

- [ ] Docker Desktop instalado a partir da fonte oficial e engine em execução.
- [ ] Requisitos de Windows/WSL/virtualização conferidos na documentação atual.
- [ ] Espaço em disco suficiente para imagens e volumes.
- [ ] `.env` criado localmente a partir de `.env.example`.
- [ ] Senha do banco trocada por senha exclusiva do laboratório.
- [ ] `.env` não foi fotografado, enviado ou versionado.
- [ ] Compose mantém `127.0.0.1:8080:80` e banco sem porta publicada.
- [ ] `docker compose config --quiet` passou sem erro.

## Subida e primeiro acesso

- [ ] `docker compose up -d` executado.
- [ ] `docker compose ps` mostrou `glpi` e `db`.
- [ ] `http://127.0.0.1:8080` abriu.
- [ ] Versão do GLPI registrada: __________
- [ ] Versão do Docker/Compose registrada: __________
- [ ] Contas padrão trocadas e/ou desativadas.
- [ ] Usuários fictícios criados/conferidos.
- [ ] Grupo `Suporte N1` criado/conferido.
- [ ] Categorias mínimas criadas/conferidas.
- [ ] Prioridades/SLA de laboratório conferidos.

## Chamado 1 — spooler

- [ ] Chamado criado com relato fictício.
- [ ] Impacto, urgência e prioridade justificados.
- [ ] Previsão escrita antes do comando.
- [ ] Estado do spooler coletado antes da ação.
- [ ] Fila/impressora conferidas sem apagar trabalho de outra pessoa.
- [ ] Ação corretiva registrada.
- [ ] Página de teste/validação registrada.
- [ ] Solução e KB preenchidas.
- [ ] Chamado fechado após validação fictícia.

## Chamado 2 — DNS

- [ ] Chamado criado com relato fictício.
- [ ] Sintoma separado de diagnóstico.
- [ ] `ipconfig /all` coletado e interpretado.
- [ ] `nslookup` de nome válido executado.
- [ ] `nslookup` de nome fictício executado para comparar erro.
- [ ] Conectividade testada sem concluir além do resultado.
- [ ] Nenhuma troca de DNS feita sem justificativa/autorização.
- [ ] Solução ou escalonamento registrado com evidências.
- [ ] Validação e KB preenchidas.

## Chamado 3 — conta bloqueada

- [ ] Chamado criado sem senha e sem dado pessoal real.
- [ ] Mensagem exata e horário do bloqueio registrados.
- [ ] Perguntas sobre troca de senha, outro dispositivo e suspeita de phishing feitas.
- [ ] Identidade do solicitante fictício validada pelo procedimento do laboratório.
- [ ] Decisão registrada: desbloquear/resetar ou escalonar para Segurança.
- [ ] Login validado após a ação.
- [ ] Orientação de senha/MFA registrada sem pedir a senha.
- [ ] KB e fechamento preenchidos.

## Evidências e encerramento

- [ ] Prints revisados e recortados.
- [ ] Nenhuma senha, token, `.env` ou dado real nas evidências.
- [ ] Arquivos nomeados com data, chamado e antes/depois.
- [ ] Três chamados têm acompanhamento, solução e validação.
- [ ] Bernardo explicou os três casos sem ler.
- [ ] Pendências reais anotadas abaixo.
- [ ] `docker compose down` executado sem `-v`.

## Registro da execução

- **Data:** 
- **Início/fim:** 
- **O que funcionou:** 
- **O que falhou:** 
- **O que foi diferente do roteiro:** 
- **Pendências:** 
- **Status honesto ao final:** não executado / instalado / parcialmente executado / três chamados concluídos
