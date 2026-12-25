# Runbook 02 — Sistema lento ou travando

**Uso:** separar lentidão local, de rede e da aplicação antes de escalar.

## Sintomas comuns
- Telas demoram para abrir, relatório não termina ou aparece tela branca.
- Sistema congela em uma ação específica ou em horários de pico.
- Apenas um usuário/estação ou toda a equipe percebe lentidão.

## Perguntas de diagnóstico
1. Desde quando começou e houve atualização, troca de rede ou aumento de volume?
2. Quais telas/ações estão lentas? Quanto tempo leva, aproximadamente?
3. Afeta um usuário, uma estação, um setor ou todos?
4. Outros sites/sistemas também estão lentos nessa máquina/rede?
5. Existe alternativa temporária para continuar trabalhando?

## Passos seguros
1. Reproduzir com passos mínimos e cronometrar: ação, horário, duração e resultado.
2. Testar janela anônima/outro navegador e fechar abas/processos pesados com ciência do usuário.
3. Verificar conexão local e comparar com outra estação na mesma rede.
4. Limpar cache do site afetado somente se o procedimento interno permitir; avisar sobre novo login.
5. Reduzir filtros/período do relatório para testar se o volume de dados influencia.
6. Não reiniciar servidor, banco ou serviço de produção a partir do N1 sem autorização/runbook oficial.

## Evidências a coletar
- Usuário, estação, navegador/versão, rede, URL/tela e horário com fuso.
- Tempo medido de 2–3 tentativas e comparação com usuário/estação normal.
- Print/vídeo curto do comportamento e mensagem literal, sem dados sensíveis.
- Escopo: quantos usuários/lojas afetados e se há workaround.

## Critério de escalonamento
- Lentidão generalizada, operação parada, timeouts repetidos ou degradação após deploy.
- Problema reproduzível em rede/estação saudável ou ligado a relatório/processo crítico.
- Escalar para N2/Aplicação com medições, escopo, horários e testes comparativos.

## Resposta-modelo ao usuário
> Vou registrar a lentidão com medição para não tratar no achismo. Pode me dizer qual tela está lenta, desde que horas e quanto tempo ela leva para abrir? Se possível, teste também em janela anônima e me diga se colegas do setor percebem o mesmo. Com isso eu confirmo se é local, rede ou aplicação e escalo se necessário.
