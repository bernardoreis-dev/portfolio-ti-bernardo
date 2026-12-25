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

Também acompanha uma base com **12 chamados sintéticos** e **6 runbooks** curtos para situações frequentes de suporte SaaS/Service Desk N1.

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

Os testes cobrem normalização de acentos, classificação das seis categorias, matriz de prioridade, SLA de chamado crítico, escalonamento por segurança, justificativas e integridade da base sintética.

## Método

1. **Normalização:** o texto é convertido para minúsculas e sem acentos para comparar termos em português.
2. **Categoria:** cada categoria tem uma lista explícita de palavras/expressões. Vence a categoria com mais termos encontrados; o desempate segue a ordem declarada no código, priorizando categorias operacionais específicas.
3. **Impacto:** procura sinais de alcance — uma pessoa, equipe/setor ou operação inteira. Se nada é informado, assume 1/3 e recomenda perguntar.
4. **Urgência:** procura sinais de bloqueio/prazo. Se nada é informado, assume 1/3 e recomenda confirmar.
5. **Prioridade:** matriz impacto × urgência gera P1 crítica, P2 alta, P3 média ou P4 baixa.
6. **SLA:** valores ilustrativos por prioridade, apenas para demonstrar raciocínio de fila. Em uma empresa real, o SLA viria do contrato/política interna.
7. **Escalonamento:** P1 ou sinais como operação parada, vazamento de dados, fraude, cobrança duplicada e perda de dados geram recomendação de escalar, com destino conforme a categoria/risco.
8. **Explicabilidade:** toda decisão lista os termos que a sustentaram. Se o texto é ambíguo, a saída manda confirmar manualmente em vez de fingir certeza.

## Runbooks incluídos

| Arquivo | Situação |
|---|---|
| [`runbooks/01-login-senha.md`](runbooks/01-login-senha.md) | Login, senha, MFA e permissão |
| [`runbooks/02-sistema-lento.md`](runbooks/02-sistema-lento.md) | Lentidão, travamento e tela branca |
| [`runbooks/03-erro-api-integracao.md`](runbooks/03-erro-api-integracao.md) | HTTP, webhook, token e sincronização |
| [`runbooks/04-impressora.md`](runbooks/04-impressora.md) | Impressora, fila e etiquetas |
| [`runbooks/05-rede-wifi.md`](runbooks/05-rede-wifi.md) | Rede, Wi-Fi e VPN |
| [`runbooks/06-pdv-caixa.md`](runbooks/06-pdv-caixa.md) | PDV, pin pad/TEF e venda interrompida |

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
│   └── 06-pdv-caixa.md
└── tests/
    └── test_triagem_chamados.py
```

## Limitações conhecidas

- Regras por palavras-chave não entendem contexto, negação ou ironia. Exemplo: “não é urgente” pode ser lido como sinal de urgência se a expressão não estiver prevista.
- A classificação depende da qualidade do relato. Chamado vago exige perguntas de diagnóstico antes de fechar prioridade.
- Impacto/urgência padrão 1/3 é uma escolha conservadora de demonstração; em operação real, o analista deve confirmar alcance e prazo.
- SLA, filas e destinos de escalonamento são exemplos genéricos, não política de uma empresa específica.
- O simulador não acessa ITSM, e-mail, chat, base de conhecimento ou sistema de clientes. Ele apenas processa o CSV local informado.
- Nenhum dado real foi usado: nomes, lojas, usuários e chamados da base são fictícios.

## Competências demonstradas

- Triagem e priorização de chamados com matriz impacto × urgência.
- Escrita de runbooks e respostas-modelo claras para usuários.
- Coleta de evidências e escalonamento responsável para N2/especialistas.
- Noções de APIs REST/HTTP, rede, acesso/MFA, periféricos e operação de PDV.
- Python com biblioteca padrão, CSV/JSON, dataclasses, argparse e testes `unittest`.
- Documentação honesta de método, riscos e limitações.

## Próximas evoluções possíveis

- Tratar negações simples e sinônimos com testes adicionais.
- Adicionar campos estruturados de impacto/urgência ao CSV para comparar texto livre × formulário.
- Gerar relatório agregado por categoria/prioridade a partir de uma base sintética maior.
- Criar uma interface web simples somente depois de validar as regras com mais casos de teste.
