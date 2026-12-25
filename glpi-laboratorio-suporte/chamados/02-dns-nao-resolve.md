# Chamado 02 — DNS não resolve nomes

> **Cenário fictício executado em laboratório em 25/12/2026** (resultado em `../EVIDENCIAS.md`; abaixo, o roteiro usado). Os comandos abaixo são de leitura/diagnóstico. Não troque o DNS do computador, roteador ou rede só para testar; mudança de configuração exige justificativa, registro do valor anterior e autorização no ambiente real.

## Relato do usuário

**Solicitante fictício:** Usuário Lab — Atendimento  
**Estação fictícia:** `PC-LAB-02`

> “O navegador diz que não encontrou o endereço do sistema interno. Ontem abria. O ícone de rede parece normal e consigo abrir alguns sites, mas o sistema da empresa não entra. Preciso atender clientes e estou usando o computador do colega quando dá.”

## Triagem

- **Categoria:** Rede e DNS
- **Tipo:** Incidente
- **Impacto:** 2 — um usuário afetado inicialmente, com workaround parcial no computador do colega. Se mais pessoas relatarem, impacto sobe.
- **Urgência:** 2 — atendimento prejudicado, mas ainda há workaround.
- **Prioridade sugerida:** P3 — Média; P2 se o setor inteiro perder o sistema ou o workaround acabar.
- **Fila:** Suporte N1, com escalonamento para Infraestrutura N2 se DNS/DHCP/rede interna for a causa.
- **SLA de laboratório:** primeira resposta em até 4 h; solução alvo em até 24 h.

## Perguntas N1

1. Qual é a mensagem exata do navegador e qual nome/endereço você digitou? Não peça senha.
2. Desde quando começou? Funcionava hoje mais cedo?
3. É só o sistema interno ou qualquer site falha?
4. Outro colega no mesmo setor consegue abrir?
5. Você está no cabo ou Wi-Fi? Trocou de rede, mesa ou equipamento?
6. VPN é necessária para esse sistema? Ela está conectada?
7. Houve troca de senha, atualização, queda de energia ou mudança de roteador/switch?
8. O relógio do computador está correto? Erro de certificado é diferente de erro de DNS.

## Reprodução segura

1. Tentar abrir o nome fictício do laboratório ou um nome público conhecido, sem credencial.
2. Registrar a mensagem exata: “não foi possível encontrar o endereço”, timeout, erro de certificado ou página do sistema são sintomas diferentes.
3. Comparar com um segundo nome conhecido.
4. Se houver outro computador fictício/colega no cenário, comparar o mesmo nome nele.

Não use nome interno real da empresa no laboratório. Para treinar, use um domínio público conhecido para sucesso e um nome claramente fictício para erro, por exemplo `sistema-lab.invalid`. O sufixo `.invalid` é reservado para nomes que não devem resolver; ele serve para ver a mensagem de falha sem depender de um site real.

## Evidências e comandos seguros

No PowerShell ou Prompt de Comando:

```powershell
ipconfig /all
nslookup example.com
nslookup sistema-lab.invalid
Resolve-DnsName example.com -Type A
```

Use `example.com` como nome público de teste ou outro nome aprovado no laboratório. `Resolve-DnsName` pode não existir em todas as edições/ambientes; se falhar por comando ausente, registre e use `nslookup`.

Para conectividade básica, somente se fizer sentido e sem varrer rede:

```powershell
ping <gateway-informado-no-ipconfig>
```

Troque pelo gateway mostrado no seu `ipconfig /all`. Não copie IP de tutorial. Ping sem resposta não prova sozinho que a rede caiu: alguns destinos bloqueiam ICMP.

Previsões antes de rodar:

- `ipconfig /all` deve mostrar IP, máscara, gateway e servidores DNS coerentes com a rede do laboratório. IP começando em `169.254` sugere falha de DHCP/APIPA e muda a investigação.
- `nslookup example.com` deve retornar servidor DNS e pelo menos um endereço se a resolução pública estiver funcionando.
- `nslookup sistema-lab.invalid` deve falhar/não encontrar; isso mostra a mensagem de nome inexistente e evita confundir qualquer erro com “DNS caiu”.
- Se nome público resolve e só o nome interno fictício falha, hipóteses incluem registro interno ausente, sufixo DNS, VPN ou servidor DNS errado — não é automaticamente “sem internet”.

Evidências mínimas:

- mensagem do navegador ou descrição exata;
- trecho relevante de `ipconfig /all` com IP/gateway/DNS, recortado;
- saída de `nslookup` válido e fictício;
- comparação com outro usuário/estação, se houver;
- decisão de solução ou escalonamento.

## Hipóteses

| Hipótese | Teste | Apoia | Descarta/enfraquece |
|---|---|---|---|
| Sem IP válido/DHCP | `ipconfig /all` | `169.254.x.x`, sem gateway ou sem DNS | IP/gateway/DNS coerentes |
| DNS configurado errado | `ipconfig /all` + `nslookup` | Servidor DNS inesperado e consultas falham | DNS esperado e nome público resolve |
| Nome interno sem registro/sufixo errado | Comparar nome curto e FQDN fictício; outro usuário | Só o nome interno falha | Nome interno resolve em outra estação com mesmo DNS |
| VPN desconectada | Conferir estado da VPN e requisito do sistema | Sistema interno só abre com VPN e ela está fora | VPN conectada ou sistema é público |
| Sistema fora do ar | Outro usuário/rede; mensagem do servidor | Nome resolve, mas conexão/serviço falha para todos | Só um usuário falha |
| Cache DNS local desatualizado | Comparar `nslookup` e navegador; procedimento aprovado | `nslookup` resolve novo endereço e navegador usa antigo | Ambos falham igual |

## Solução / workaround

### Se for só nome digitado errado ou atalho antigo

1. Corrigir o nome/atalho fictício.
2. Testar novamente com o usuário.
3. Registrar nome correto na KB, sem credencial.

### Se o DNS estiver errado na estação

Não “troque para 8.8.8.8” como reflexo. Em empresa, DNS interno pode ser necessário para sistema interno, Active Directory e nomes locais. O N1 deve:

1. registrar DNS atual e DNS esperado conforme padrão conhecido;
2. verificar se a configuração veio por DHCP ou foi manual;
3. corrigir apenas se houver procedimento/autorização;
4. testar nome público e interno depois;
5. escalonar se DHCP estiver entregando configuração errada para mais pessoas.

### Se houver suspeita de cache

`ipconfig /flushdns` limpa o cache do resolvedor local. É uma ação de baixo impacto em estação comum, mas ainda deve ser registrada e não substitui diagnóstico. Use somente depois de coletar evidência e se fizer sentido para a hipótese:

```powershell
ipconfig /flushdns
nslookup example.com
```

Se nada mudar, não repita o comando em loop; avance na hipótese.

### Workaround

- Usar estação autorizada que resolve o sistema, sem compartilhar senha.
- Acessar pelo endereço oficial alternativo somente se a empresa tiver um procedimento conhecido; não ensine usuário a decorar IP interno nem ignorar erro de certificado.
- Se for setor inteiro, comunicar impacto e escalonar como incidente maior.

## Escalonamento para Infraestrutura N2

Escalone quando:

- vários usuários não resolvem nomes internos;
- DHCP entrega IP/DNS errado;
- servidor DNS interno não responde;
- registro DNS precisa ser criado/corrigido;
- VPN, firewall ou rota interna é a causa provável;
- o nome resolve, mas o serviço interno está fora para todos.

Envie: horário de início, usuários afetados, nome que falha, mensagem exata, `ipconfig /all` recortado, resultados de `nslookup`, comparação com outra estação e workaround atual.

## Validação com o usuário

> “Agora o sistema abre pelo nome correto? A mensagem de endereço não encontrado sumiu? Você consegue chegar à tela de login sem compartilhar sua senha comigo?”

Validação é chegar ao serviço esperado, não apenas `nslookup` responder. Se o nome resolve mas o sistema mostra erro de aplicação, abra/atualize o chamado com novo sintoma e escale para a fila do sistema.

## Fechamento modelo

**Causa:** preencher somente com o que a evidência mostrar — por exemplo, atalho com nome antigo, DNS manual incorreto, VPN desconectada ou registro interno ausente escalonado.  
**Ação:** testes de IP/DNS executados, comparação com nome válido/fictício e correção autorizada ou escalonamento.  
**Validação:** solicitante fictício acessou a tela esperada pelo nome correto.  
**Prevenção/KB:** registrar nome oficial do sistema, dependência de VPN/DNS interno e testes mínimos antes de trocar configuração.

## KB / runbook curto

**Título:** Sistema não abre por nome — checagem DNS N1

1. Pegar mensagem exata, nome digitado, horário e alcance.
2. Rodar `ipconfig /all` e conferir IP/gateway/DNS.
3. Rodar `nslookup` de nome conhecido e comparar com nome fictício.
4. Separar: sem IP, DNS errado, nome interno, VPN, serviço fora.
5. Não trocar DNS público por impulso em rede corporativa.
6. Escalonar com evidências se for DHCP/DNS interno ou vários usuários.

## O que NÃO fazer

- Não concluir “internet caiu” porque um site não abriu.
- Não trocar DNS para público sem entender nome interno/AD/VPN.
- Não mandar usuário ignorar erro de certificado.
- Não usar IP interno como workaround permanente.
- Não rodar scanner de rede, brute force ou teste em faixa inteira.
- Não limpar cache repetidamente sem hipótese.
- Não fechar só com `nslookup` OK se o usuário continua sem acessar o sistema.
