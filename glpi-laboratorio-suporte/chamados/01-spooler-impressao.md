# Chamado 01 — Spooler de impressão parado

> **Cenário fictício executado em laboratório em 25/12/2026** (resultado em `../EVIDENCIAS.md`; abaixo, o roteiro usado). Não simule parando serviço em computador de trabalho ou de outra pessoa. A ação corretiva abaixo é para o laboratório/controlado e deve seguir o procedimento do ambiente real quando houver um.

## Relato do usuário

**Solicitante fictício:** Usuária Lab — Financeiro  
**Estação fictícia:** `PC-LAB-01`  
**Impressora fictícia:** `IMP-LAB-01`

> “Desde as 09:10 tento imprimir um relatório e fica na fila. Não aparece erro claro, só não sai. Consigo trabalhar no sistema, mas preciso do relatório impresso para conferência. Outra impressora do setor está longe e também com fila.”

## Triagem

- **Categoria:** Impressora e spooler
- **Tipo:** Incidente
- **Impacto:** 2 — uma usuária diretamente afetada, com workaround ruim/lento em outra impressora.
- **Urgência:** 2 — trabalho continua no sistema, mas a conferência está travada.
- **Prioridade sugerida:** P3 — Média. Se o setor inteiro parar ou houver prazo crítico sem workaround, reclassificar para P2/P1 conforme impacto real.
- **Fila:** Suporte N1
- **SLA de laboratório:** primeira resposta em até 4 h; solução alvo em até 24 h. Na sessão, o atendimento é imediato para fins de estudo.

## Perguntas N1

1. Qual impressora está selecionada no documento?
2. O trabalho aparece na fila? Com qual status/mensagem?
3. É só neste computador ou outra pessoa também não imprime na mesma impressora?
4. A impressora está ligada, com papel/toner e sem luz de erro?
5. Você imprimiu hoje mais cedo? O que mudou desde então?
6. Há documento sensível na fila que não deve ser cancelado/reimpresso sem autorização?
7. Existe outra impressora utilizável enquanto investigamos?

## Reprodução segura

1. Confirmar no GLPI o relato, horário e impressora.
2. No Windows do laboratório, abrir a fila da impressora fictícia/controlada e registrar status.
3. Enviar uma página de teste conhecida, sem dado sensível, apenas se houver impressora de laboratório ou impressora virtual adequada.
4. Registrar se o trabalho entra na fila, fica retido, gera erro ou nem aparece.

Se não houver impressora física/virtual segura, reproduza só a parte do serviço: consulte o estado do spooler e documente que a impressão ponta a ponta ficou pendente. Não invente página impressa.

## Evidências e comandos seguros

Primeiro, leitura. No PowerShell:

```powershell
Get-Service -Name Spooler
Get-Printer
Get-PrintJob -PrinterName "IMP-LAB-01"
```

Troque `IMP-LAB-01` pelo nome real da impressora de laboratório, se existir. Se `Get-Printer`/`Get-PrintJob` não estiverem disponíveis na edição do Windows, registre a limitação e use a tela de impressoras/fila.

Previsão antes de rodar:

- Se a hipótese “spooler parado” estiver certa, `Get-Service -Name Spooler` mostra `Status: Stopped`.
- Se mostrar `Running`, spooler parado está descartado como causa imediata; investigar fila, driver, conexão, impressora padrão e erro do trabalho.

Evidências mínimas:

- print/recorte da fila ou status do serviço antes;
- saída relevante do comando, sem caminho pessoal;
- registro da ação;
- página de teste ou status depois;
- validação da solicitante fictícia.

## Hipóteses

| Hipótese | Como testar | Resultado que apoia | Resultado que descarta |
|---|---|---|---|
| Spooler parado | `Get-Service -Name Spooler` | `Stopped` | `Running` |
| Trabalho travado na fila | Abrir fila/`Get-PrintJob` | Um job antigo em erro/retido bloqueando os demais | Fila vazia e novo teste também falha |
| Impressora errada/offline | Conferir seleção e status | Impressora padrão diferente ou offline | Impressora correta e pronta |
| Problema físico/conexão | Painel da impressora, papel/toner, cabo/rede | Erro no equipamento ou sem comunicação | Equipamento pronto e outros imprimem |
| Driver/servidor de impressão | Comparar outro usuário/estação | Todos falham na mesma impressora | Só esta estação falha |

## Solução / workaround

### Se o spooler estiver parado no laboratório

1. Avisar no chamado que reiniciar/iniciar o serviço pode afetar trabalhos na fila.
2. Registrar jobs existentes antes da ação.
3. Com autorização do cenário controlado e PowerShell como administrador **somente se necessário**:

   ```powershell
   Start-Service -Name Spooler
   Get-Service -Name Spooler
   ```

   Se o serviço estiver em execução mas travado e o procedimento autorizar reinício:

   ```powershell
   Restart-Service -Name Spooler
   Get-Service -Name Spooler
   ```

4. Reenviar página de teste.
5. Se imprimir, pedir validação da solicitante fictícia com o relatório fictício.

### Se houver job travado

- Não cancele documento de outra pessoa sem autorização.
- Registre dono, nome do documento fictício, horário e status.
- Cancele apenas o job do laboratório ou o job autorizado, depois reteste com página de teste.
- Se jobs travarem repetidamente, escalone para investigar driver/servidor.

### Workaround enquanto investiga

- Direcionar para outra impressora autorizada, avisando sobre documento sensível e retirada imediata.
- Gerar PDF fictício para conferência em tela se o processo permitir.
- Não mandar documento real para impressora pessoal ou e-mail pessoal como “solução”.

## Validação com o usuário

Perguntar e registrar:

> “Consegue imprimir a página de teste e o relatório fictício agora? A fila limpou? Precisa reimprimir algo que ficou retido?”

Só feche depois de resposta afirmativa no cenário. Se a usuária não validar, deixe como solucionado aguardando validação conforme o fluxo do GLPI, não como sucesso confirmado.

## Fechamento modelo

**Causa:** serviço Spooler parado na estação de laboratório; trabalhos ficavam na fila sem imprimir.  
**Ação:** estado coletado antes, serviço iniciado/reiniciado conforme procedimento controlado e página de teste enviada.  
**Validação:** solicitante fictícia confirmou impressão e fila limpa.  
**Prevenção/KB:** se repetir, coletar horário, jobs na fila e eventos antes de reiniciar; recorrência deve ser escalonada para investigar driver, servidor de impressão ou falha do serviço.

Preencha com o resultado real da execução. Se o spooler já estiver rodando, a causa não é essa.

## KB / runbook curto

**Título:** Impressora não imprime e trabalho fica na fila — checagem N1

1. Confirmar impressora selecionada, erro, papel/toner e se outros usuários são afetados.
2. Ver fila e jobs retidos; não cancelar documento alheio sem autorização.
3. Consultar `Get-Service -Name Spooler`.
4. Se parado e houver procedimento/autorização, iniciar/reiniciar e testar.
5. Validar com página de teste e usuário.
6. Escalonar se for servidor de impressão, vários usuários, driver ou recorrência.

## O que NÃO fazer

- Não reiniciar spooler em servidor ou estação compartilhada sem aviso/autorização.
- Não apagar pasta de spool, driver ou impressora como primeiro passo.
- Não cancelar todos os jobs para “limpar logo”.
- Não pedir senha da usuária.
- Não imprimir documento real/sensível como teste.
- Não fechar só porque o serviço voltou a `Running`; falta validar impressão e usuário.
- Não afirmar causa raiz definitiva se só o sintoma foi resolvido.
