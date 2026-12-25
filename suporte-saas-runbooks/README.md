# Simulador de Triagem + Runbooks de Suporte SaaS/N1

**Projeto de portfólio de Bernardo da Costa Reis** — Técnico em Informática pelo Firjan SENAI Petrópolis, em retomada prática de ferramentas e buscando oportunidade júnior em suporte técnico, dados ou QA.

> **Posicionamento honesto:** este é um projeto de estudo com dados sintéticos. Ele demonstra método de triagem, documentação e Python básico/intermediário em retomada. Não representa experiência formal anterior em help desk/Service Desk nem usa dados, clientes ou sistemas reais.

## O que foi construído

Um simulador de linha de comando, somente com a biblioteca padrão do Python, que recebe chamados em CSV e recomenda:

- categoria do chamado;
- impacto e urgência de 1 a 3;
- prioridade P1–P4 por matriz transparente;
- SLA ilustrativo de primeira resposta e solução-alvo;
- fila sugerida e runbook correspondente;
- necessidade e destino de escalonamento;
- justificativas auditáveis com os termos encontrados;
- próximos passos seguros para o analista N1.

Também acompanha uma base com **12 chamados sintéticos** e **7 runbooks** curtos para situações frequentes de suporte SaaS/Service Desk N1.

## Como executar

Requer Python 3.10 ou superior. Não há dependências externas.

```bash
python3 triagem_chamados.py
```

Para usar outro CSV com as colunas `id,titulo,descricao` (e, opcionalmente, `solicitante,canal`):

```bash
python3 triagem_chamados.py caminho/para/chamados.csv
```

Para saída estruturada em JSON:

```bash
python3 triagem_chamados.py --json
```

## Como rodar os testes

```bash
python3 -m unittest discover -s tests -v
```

Os **41 testes** cobrem normalização de acentos, classificação das categorias, incluindo E-mail com runbook próprio e acesso com “usuário inválido”, matriz de prioridade, SLA de chamado crítico, escalonamento por segurança, justificativas, integridade da base sintética e regressões de frases reais: loja inteira sem vender, “todos os PDVs estão fora do ar”, “todos os pontos de venda estão indisponíveis”, “nenhum caixa está operacional” e “nenhum caixa consegue finalizar uma venda” são P1 e escalam para Operação/PDV (mas “um caixa fora do ar, os outros vendem” continua individual), phishing clicado escala para Segurança, “caixa de entrada” não é PDV, palavra dentro de outra não conta (“shopping”/“redefinir” não são rede) e negação contextual é respeitada (“não são todos os caixas”, “não houve vazamento”, “não estou parado”, “não é urgente”, “sem qualquer indício de fraude”, “não existe suspeita concreta de ransomware”, “não foi encontrada evidência material de vazamento”) sem apagar afirmativas como “sem vender”, “não consegue vender”, “sem dúvida houve fraude” e “não há evidência, mas houve invasão”. Também cobrem a política de manutenção: PDVs indisponíveis durante manutenção programada autorizada em andamento, sem impacto inesperado, ficam no máximo em P3 e não escalam automaticamente; atraso, término da manutenção com PDVs ainda indisponíveis ou ninguém conseguindo vender volta para P1 com escalonamento.

## Método

1. **Normalização:** o texto é convertido para minúsculas e sem acentos para comparar termos em português.
2. **Categoria:** cada categoria tem uma lista explícita de palavras/expressões. Vence a categoria com mais termos encontrados; o desempate segue a ordem declarada no código, priorizando categorias operacionais específicas.
3. **Negação contextual:** cada ocorrência é checada contra negadores imediatamente anteriores na mesma cláusula (“não”, “nunca”, “nenhum”, “sem” de perto etc.), sem atravessar pontuação ou contraste (“mas”). Substantivos-ponte de ausência de evidência, verbos de existência/constatação e qualificadores comuns (“sem qualquer indício/evidência/suspeita/registro de fraude”, “não existe suspeita concreta de ransomware”, “não há relato recente de invasão”, “não foi encontrada evidência material de vazamento”, “não há prova suficiente de comprometimento”) também negam o termo; palavra de conteúdo no meio quebra a ponte (“sem dúvida houve fraude” continua escalando). Termo negado não conta; se ele reaparecer afirmado em outra cláusula, conta. A negação interna da expressão do problema (“sem vender”, “não consegue vender”, “não recebe mensagens”) continua valendo como sinal afirmativo. Frases de indisponibilidade geral são geradas por combinação equipamento × ação/estado — caixas, PDVs, pontos de venda e terminais de caixa; fora do ar, indisponíveis, parados, inoperantes, não operacionais ou nenhum operacional/disponível/funcionando; ninguém consegue vender/finalizar/operar — e contam como impacto 3, urgência 3 e sinal de escalonamento.
4. **Impacto:** procura sinais de alcance — uma pessoa, equipe/setor ou operação inteira. Se nada é informado, assume 1/3 e recomenda perguntar.
5. **Urgência:** procura sinais de bloqueio/prazo. Se nada é informado, assume 1/3 e recomenda confirmar.
6. **Prioridade:** matriz impacto × urgência gera P1 crítica, P2 alta, P3 média ou P4 baixa.
7. **SLA:** valores ilustrativos por prioridade, apenas para demonstrar raciocínio de fila. Em uma empresa real, o SLA viria do contrato/política interna.
8. **Escalonamento:** P1 ou sinais como operação parada, vazamento de dados, fraude, cobrança duplicada e perda de dados geram recomendação de escalar, com destino conforme a categoria/risco.
9. **Política de manutenção:** se a indisponibilidade geral ocorre durante manutenção programada/planejada **autorizada em andamento** e o relato não traz impacto inesperado, a prioridade é limitada a P3 e não há escalonamento automático; a saída manda confirmar responsável/prazo e monitorar a janela. A exceção cai — voltando à regra normal, normalmente P1 com escalonamento para Operação/PDV — se a manutenção terminou ou atrasou, os PDVs continuam indisponíveis/fora do ar, ninguém consegue vender/finalizar, há cliente esperando/fila ou outro sinal de segurança/escalonamento além da indisponibilidade conhecida.
10. **Explicabilidade:** toda decisão lista os termos que a sustentaram. Se o texto é ambíguo, a saída manda confirmar manualmente em vez de fingir certeza.

## Runbooks incluídos

| Arquivo | Situação |
|---|---|
| [`runbooks/01-login-senha.md`](runbooks/01-login-senha.md) | Login, senha, MFA e permissão |
| [`runbooks/02-sistema-lento.md`](runbooks/02-sistema-lento.md) | Lentidão, travamento e tela branca |
| [`runbooks/03-erro-api-integracao.md`](runbooks/03-erro-api-integracao.md) | HTTP, webhook, token e sincronização |
| [`runbooks/04-impressora.md`](runbooks/04-impressora.md) | Impressora, fila e etiquetas |
| [`runbooks/05-rede-wifi.md`](runbooks/05-rede-wifi.md) | Rede, Wi-Fi e VPN |
| [`runbooks/06-pdv-caixa.md`](runbooks/06-pdv-caixa.md) | PDV, pin pad/TEF e venda interrompida |
| [`runbooks/07-email.md`](runbooks/07-email.md) | Envio/recebimento, bounce e phishing |

Cada runbook traz sintomas, perguntas de diagnóstico, passos seguros, evidências a coletar, critério de escalonamento e resposta-modelo ao usuário. Os textos reforçam limites importantes do N1: não pedir senha/token, não repetir cobrança, não alterar produção e não conceder acesso fora do fluxo oficial.

## Estrutura

```text
suporte-saas-runbooks/
├── README.md
├── triagem_chamados.py
├── exemplos_chamados_sinteticos.csv
├── runbooks/
│   ├── 01-login-senha.md
│   ├── 02-sistema-lento.md
│   ├── 03-erro-api-integracao.md
│   ├── 04-impressora.md
│   ├── 05-rede-wifi.md
│   ├── 06-pdv-caixa.md
│   └── 07-email.md
└── tests/
    ├── test_triagem_chamados.py
    └── test_regressoes_triagem.py
```

## Limitações conhecidas

- É regra por vocabulário, não NLP completo: a negação só é entendida no escopo curto e na mesma cláusula, através de palavras-ponte conhecidas. Ironia, negação distante (“não é verdade que...” com oração longa no meio), substantivo/qualificador interveniente fora da lista de ponte (ex.: “sem registro no sistema de fraude”) e duplo sentido continuam exigindo leitura humana. Termos genéricos de segurança como “ataque” e “comprometimento” podem gerar falso positivo fora do contexto de TI. Indisponibilidade geral é reconhecida nas formulações combinatórias previstas para caixas/PDVs/pontos de venda/terminais de caixa; sinônimos fora delas (ex.: “frente de caixa toda travada”) podem exigir reclassificação manual. A exceção de manutenção depende de o relato dizer explicitamente que ela é programada/planejada, autorizada e está em andamento, sem impacto inesperado; janela autorizada descrita com outras palavras, ou impacto omitido no relato, exige confirmação humana antes de baixar a prioridade.
- A classificação depende da qualidade do relato. Chamado vago exige perguntas de diagnóstico antes de fechar prioridade.
- Impacto/urgência padrão 1/3 é uma escolha conservadora de demonstração; em operação real, o analista deve confirmar alcance e prazo.
- SLA, filas e destinos de escalonamento são exemplos genéricos, não política de uma empresa específica.
- O simulador não acessa ITSM, e-mail, chat, base de conhecimento ou sistema de clientes. Ele apenas processa o CSV local informado.
- Nenhum dado real foi usado: nomes, lojas, usuários e chamados da base são fictícios.

