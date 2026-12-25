# Perguntas de entrevista — GLPI laboratório

> Respostas-modelo para estudo. Só use a versão “eu fiz” depois de executar. Antes disso, a resposta honesta é que o laboratório está preparado e ainda não foi executado.

## 1. Você já trabalhou com GLPI em produção?

**Resposta honesta:** Não. Eu preparei um laboratório local com Docker para aprender o fluxo de chamados sem expor dados reais. Depois de executar, consigo mostrar três chamados fictícios com triagem, evidências, solução e validação. Não apresento isso como experiência em empresa; apresento como prova de estudo e método.

Se ainda não executou, diga exatamente: “O material está pronto, mas ainda não executei; não vou afirmar que já operei o GLPI.”

## 2. Como você classifica impacto, urgência e prioridade?

Impacto é a extensão: uma pessoa, uma equipe ou um processo inteiro. Urgência é o quanto o trabalho está parado agora e se existe workaround. Prioridade combina os dois. Uma impressora parada para uma pessoa com outra impressora disponível não é igual a um setor inteiro sem imprimir documento essencial.

## 3. Um usuário diz “a internet caiu”. Qual é seu primeiro passo?

Eu não aceito “internet caiu” como diagnóstico. Pergunto o que exatamente falha, desde quando, se é só ele ou mais pessoas, qual mensagem aparece e se algo mudou. Depois testo em camadas: configuração IP/DNS com `ipconfig /all`, resolução com `nslookup`, conectividade com o gateway/serviço quando fizer sentido. Cada teste precisa descartar uma hipótese.

## 4. Como você diferencia problema de DNS de falta de conectividade?

Se o computador tem IP/gateway coerentes e alcança um destino por IP, mas não resolve nomes, a suspeita de DNS aumenta. Se nem gateway responde ou o IP está inválido/APIPA, o problema pode estar antes do DNS. `nslookup` de um nome válido e de um nome fictício ajuda a comparar resposta e erro, mas um comando sozinho não fecha diagnóstico.

## 5. Impressora não imprime. Você reinicia o spooler de imediato?

Não como primeiro gesto automático. Primeiro confirmo impressora selecionada, fila, erro exibido, se outros usuários imprimem, papel/toner/conexão e estado do serviço com `Get-Service Spooler`. Reiniciar o spooler pode afetar trabalhos na fila; em ambiente real, sigo procedimento e aviso impacto. No laboratório, registro antes/depois e valido com página de teste.

## 6. Usuário está com conta bloqueada. Você pede a senha para testar?

Nunca. Senha não se pede por chamado, telefone ou chat. Confirmo identidade pelo procedimento da empresa, mensagem exata, horário, tentativas recentes, troca de senha e dispositivos que podem estar usando credencial antiga. Se houver sinal de phishing, tentativas estranhas ou acesso indevido, escalono para Segurança em vez de só desbloquear.

## 7. Quando você escalona para o N2?

Quando a causa provável está fora do meu acesso ou procedimento: servidor de impressão, DNS/DHCP, rede, permissão administrativa, falha recorrente ou risco de impacto maior. Escalonamento bom leva relato, impacto, testes feitos, resultados, evidências, hipótese e pedido claro. Não é só transferir o chamado.

## 8. O que é um bom fechamento de chamado?

Causa ou hipótese restante, ação aplicada, teste de validação com o usuário, horário e prevenção/KB. “Resolvido” sozinho não ensina o próximo técnico e não prova que o usuário voltou a trabalhar.

## 9. Como você usou IA/vibe code nesse laboratório?

Usei IA para montar roteiros e checklists pequenos, mas o critério foi prever o resultado, executar, quebrar o cenário de propósito, comparar e explicar sem ler. Script que eu não entendo não entra. Também não uso IA para inventar evidência: print e resultado precisam vir da execução real do laboratório.

## 10. Por que rodar GLPI em Docker local e não expor na internet?

Porque é estudo com contas e dados fictícios. O Compose publica só em `127.0.0.1:8080`, o banco não publica porta e as senhas são exclusivas do laboratório. Expor uma instalação de estudo com contas padrão seria risco sem benefício.

## 11. O que esse laboratório não prova?

Não prova experiência com Active Directory, servidor de impressão corporativo, rede de empresa, SLA real, volume de chamados ou usuário de verdade sob pressão. Ele prova que estou estudando fluxo N1, registro, testes básicos e comunicação. O próximo passo seria executar, guardar evidências e depois praticar cenários mais próximos de suporte real sem inventar histórico.

## 12. Conte um caso do laboratório em 60 segundos

Modelo depois de executar:

“Um usuário fictício relatou que não imprimia. Classifiquei como impacto individual porque havia workaround, urgência média e prioridade P3. Conferi fila e estado do spooler antes de agir; o serviço estava parado. Apliquei o procedimento do laboratório, validei com página de teste, registrei antes/depois e criei KB. Se fosse servidor de impressão afetando o setor, impacto e prioridade subiriam e eu escalonaria com as evidências.”
