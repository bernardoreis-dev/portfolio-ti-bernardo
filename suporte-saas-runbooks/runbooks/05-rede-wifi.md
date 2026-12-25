# Runbook 05 — Rede, Wi-Fi e VPN

**Uso:** isolar falha de dispositivo, rede local, internet ou serviço remoto.

## Sintomas comuns
- Wi-Fi conectado sem internet, quedas frequentes ou sinal fraco.
- Somente um aparelho não conecta ou VPN falha na autenticação/conexão.
- Sistema SaaS não abre, mas outros sites funcionam, ou vice-versa.

## Perguntas de diagnóstico
1. Afeta um aparelho, um setor, a loja inteira ou vários locais?
2. Rede cabeada funciona? Outros sites abrem ou só o sistema falha?
3. Desde quando começou e houve queda de energia, troca de roteador ou obra?
4. Qual mensagem exata aparece no Wi-Fi/VPN e em qual aparelho?
5. Existe link/roteador alternativo ou operação offline autorizada?

## Passos seguros
1. Confirmar modo avião, Wi-Fi ligado, rede correta e esquecer/reconectar somente com a senha oficial disponível.
2. Aproximar-se do ponto de acesso e testar outro aparelho na mesma rede.
3. Testar cabo de rede, outro navegador e um site conhecido para separar DNS/aplicação de conectividade.
4. Reiniciar estação e, se autorizado, modem/roteador uma vez, aguardando sincronização e avisando os usuários.
5. Para VPN, validar usuário pelo fluxo oficial, horário do aparelho e rede de origem; nunca pedir senha/código.
6. Não alterar firewall, DNS, rotas ou configurações do roteador sem autorização do N2.

## Evidências a coletar
- Local, rede/SSID, aparelho, horário de início e escopo afetado.
- Resultados: cabeado × Wi-Fi, outro aparelho, outros sites e mensagem literal.
- IP/gateway/DNS apenas se o procedimento interno solicitar e sem expor dados desnecessários.
- Luzes/status de modem, roteador e switch por foto quando seguro.

## Critério de escalonamento
- Loja/setor inteiro sem rede, link principal e alternativo indisponíveis ou operação parada.
- Falha recorrente de VPN para vários usuários ou suspeita de acesso indevido.
- Escalar para N2/Infraestrutura ou provedor com escopo, horários e testes comparativos.

## Resposta-modelo ao usuário
> Preciso confirmar o alcance da falha: é só no seu aparelho ou colegas também estão sem rede? Se puder, teste um site conhecido e, se houver cabo, compare com a conexão cabeada. Me passe a mensagem exata e desde que horas começou. Não altere configurações do roteador por enquanto; com esses testes eu escalo para rede/provedor se necessário.
