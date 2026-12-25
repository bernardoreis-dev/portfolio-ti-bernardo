# Laboratório GLPI de suporte N1

> **Status: EXECUTADO em laboratório local em 25/12/2026.** GLPI 12.0.3 em Docker/WSL 2, acessível só em `127.0.0.1:8080`, dados fictícios. Três chamados foram abertos, diagnosticados, solucionados e fechados, cada um com artigo de base de conhecimento. Não é experiência profissional: solicitante e validação foram fictícios/simulados, a impressora foi virtual e não havia AD/IdP nem DNS interno reais. Evidência completa e limitações em [`EVIDENCIAS.md`](EVIDENCIAS.md). As seções abaixo são o roteiro usado na execução.

## Objetivo

Aprender o fluxo básico de um service desk no GLPI — abertura, triagem, categoria, impacto, urgência, prioridade, atribuição, acompanhamento, solução, validação e fechamento — usando três incidentes fictícios comuns de suporte N1:

1. spooler de impressão parado;
2. DNS não resolve nomes;
3. conta bloqueada/senha.

O produto final da sessão não é “um GLPI bonito”. É conseguir responder, com evidência: **o que o usuário relatou, o que foi testado, o que cada resultado descartou, qual foi a solução ou escalonamento e como o usuário validou**.

## Arquitetura escolhida

```text
Navegador no Windows
        |
        | http://127.0.0.1:8080  (somente este computador)
        v
Container glpi  (imagem oficial glpi/glpi)
        |
        | rede interna do Docker Compose
        v
Container db    (MySQL, sem porta publicada no Windows)
        |
Volumes nomeados: glpi_data e db_data
```

O `docker-compose.yml` desta pasta foi adaptado do exemplo oficial do repositório `glpi-project/docker-images`. As adaptações de laboratório são deliberadas:

- porta publicada como `127.0.0.1:8080:80`, para não expor o GLPI à rede local nem à internet;
- `restart: "no"`, para o laboratório não subir sozinho toda vez que o Docker iniciar;
- senha do banco definida localmente em `.env`, nunca versionada;
- volumes nomeados, para `docker compose down` parar sem apagar os dados do laboratório.

A imagem usa a tag oficial `latest` do exemplo. Isso é simples para estudo, mas **não é reprodutível para sempre**: a versão pode mudar entre instalações. Na execução, registre a versão que realmente subiu (tela do GLPI e saída de `docker compose images`). Se um dia for publicar evidência, fixe a versão/digest que foi testada em vez de fingir que `latest` é uma versão.

## Qual caminho usar no Windows?

### Caminho preferido: Docker Desktop com WSL 2

Use se o Windows e o hardware atenderem aos requisitos atuais do Docker Desktop, a virtualização estiver habilitada e houver espaço em disco. É o caminho mais curto porque o projeto GLPI mantém imagem oficial e exemplo de Compose; você não precisa montar Apache, PHP e banco manualmente.

Antes de instalar qualquer coisa, confira a documentação oficial do Docker para Windows, porque edição/build do Windows, versão do WSL e requisitos mudam. Não instale a partir de site de download aleatório.

### Alternativa: máquina virtual Linux

Considere uma VM Ubuntu se o Docker Desktop não puder ser usado, mas a virtualização funcionar e houver RAM/disco sobrando. Dentro da VM, o caminho continua sendo Docker Compose oficial ou a instalação Linux documentada pelo GLPI. É mais pesado e consome uma sessão só de preparação; para pouco tempo, não é a primeira escolha.

Critérios para escolher VM:

- você quer isolar tudo do Windows;
- Docker Desktop está indisponível/incompatível;
- aceita gastar mais tempo com rede, snapshot e atualização da VM;
- mantém a VM em rede NAT/host-only e acessa o GLPI só localmente.

### Não recomendado para esta sessão: XAMPP

XAMPP pode até servir para estudar PHP localmente, mas não é o caminho oficial usado aqui e mistura versões de Apache/PHP/MariaDB, permissões e extensões diferentes do ambiente documentado do GLPI. O risco é gastar a sessão brigando com a pilha em vez de aprender atendimento. Só reconsiderar se Docker e VM forem inviáveis — e, nesse caso, tratar como experimento separado, sem expor portas e sem chamar de instalação padrão.

## Pré-requisitos

- Windows com navegador atualizado;
- Docker Desktop instalado e aberto, com backend WSL 2, **ou** decisão consciente de usar VM;
- PowerShell;
- pelo menos alguns GB livres para imagens e volumes — confirme o espaço antes do primeiro `up`;
- 45–60 minutos sem interrupção para a sessão de chamados, fora o tempo de baixar imagens na primeira instalação;
- uma senha **só do laboratório**, diferente de e-mail, banco, Windows e qualquer conta real;
- nenhum dado real de empresa, cliente, colega ou do Assaí.

Verificações rápidas no PowerShell:

```powershell
winver
wsl --status
wsl --version
docker version
docker compose version
```

Resultado esperado: os comandos respondem sem erro e o Docker Desktop mostra o engine em execução. Se `docker` não for reconhecido ou o engine estiver parado, pare e resolva isso antes de abrir chamado. Não “contorne” instalando três ferramentas ao mesmo tempo.

## Instalação passo a passo verificável

> Não execute esta seção automaticamente. Ela é o roteiro para quando Bernardo decidir fazer a sessão.

1. Abra o PowerShell **na pasta** `glpi-laboratorio-suporte`.
2. Crie o arquivo local de ambiente a partir do exemplo:

   ```powershell
   Copy-Item .env.example .env
   notepad .env
   ```

3. Troque `GLPI_DB_PASSWORD` por uma senha longa e exclusiva do laboratório. Não use senha real, não mande print do `.env` e não publique esse arquivo.
4. Valide a sintaxe e a interpolação do Compose:

   ```powershell
   docker compose config --quiet
   ```

   Se houver erro, leia a linha indicada e corrija antes de continuar. Evite `docker compose config` sem `--quiet` em print, porque a saída expandida pode mostrar a senha.
5. Suba os containers:

   ```powershell
   docker compose up -d
   docker compose ps
   ```

   Resultado esperado: serviços `glpi` e `db` criados/em execução. Na primeira vez, baixar imagens e inicializar o banco pode demorar; isso não conta como falha imediata.
6. Se a página não abrir, olhe os logs recentes antes de apagar qualquer coisa:

   ```powershell
   docker compose logs --tail=100 glpi
   docker compose logs --tail=100 db
   ```

   Não cole logs completos em público sem revisar: podem conter caminhos, nomes de container e detalhes do ambiente.
7. Abra no navegador:

   ```text
   http://127.0.0.1:8080
   ```

   Resultado esperado: tela de login/instalação do GLPI. Se aparecer assistente de instalação pedindo banco, confira se as cinco variáveis `GLPI_DB_*` existem no `.env`; no Compose, o host do banco é `db`, não `localhost`.
8. Faça o primeiro acesso conforme a versão instalada e os avisos da tela. Instalações novas do GLPI tradicionalmente criam contas padrão conhecidas; trate isso como risco imediato: troque as senhas padrão e/ou desative contas que não serão usadas antes de criar os chamados. Use contas fictícias de laboratório para solicitante e técnico.
9. Registre no checklist: data, versão do GLPI, versão do Docker/Compose, sistema operacional e se a porta ficou só em `127.0.0.1`.
10. Ao terminar a sessão, pare o laboratório preservando os dados:

    ```powershell
    docker compose down
    ```

    **Não** use `docker compose down -v` na rotina: a opção `-v` apaga os volumes, ou seja, banco e arquivos do laboratório. Só use se a intenção for destruir o laboratório e você tiver certeza de que não há evidência necessária nele.

## Segurança do laboratório

- **Só local:** mantenha `127.0.0.1:8080:80`. Não troque para `8080:80`, não abra porta no roteador e não use túnel público.
- **Banco sem porta publicada:** o serviço `db` não publica `3306` no Windows; o GLPI fala com ele pela rede interna do Compose.
- **Senhas de laboratório:** únicas, longas e diferentes de qualquer senha real. Contas padrão devem ser alteradas/desativadas no primeiro acesso.
- **Dados fictícios:** nomes como “Usuária Fictícia — Financeiro”, estações como `PC-LAB-01` e impressora `IMP-LAB-01`. Nada de CPF, telefone, e-mail real, senha de usuário ou print de sistema da empresa.
- **Evidência limpa:** antes de guardar print, confira se aparecem usuário do Windows, IP interno desnecessário, caminho com nome pessoal, notificações ou abas abertas. Recorte só a parte útil.
- **Sem comando destrutivo:** os chamados usam primeiro comandos de leitura. Reiniciar serviço, limpar cache ou desbloquear conta só no cenário controlado e com registro do antes/depois.
- **`.env` fora do Git:** o `.gitignore` desta pasta ignora `.env` e evidências brutas. Confira antes de qualquer publicação futura.

## Configuração mínima sugerida no GLPI

Os nomes de menu variam por versão e idioma. Na execução, anote o caminho real que você usou; não decore um caminho de tutorial como se tivesse visto na sua tela.

### Usuários e grupos fictícios

- Solicitante: `usuario.lab` — perfil de solicitante/autoatendimento, se disponível.
- Técnico N1: `tecnico.n1` — atendimento e atualização dos chamados.
- Grupo/fila: `Suporte N1`.
- Escalonamento fictício: `Infraestrutura N2` e `Segurança da Informação`, apenas para registrar destino quando o N1 não resolve.

Não crie usuário com nome de colega real. Não reutilize senha pessoal.

### Categorias

- `Acesso e senha`
- `Impressora e spooler`
- `Rede e DNS`
- `Software`
- `Hardware`
- `E-mail`
- `Segurança da informação`
- `Outros` — usar pouco; se tudo cai em Outros, a categoria não ajuda a medir nada.

### Impacto, urgência e prioridade

Use impacto = quantas pessoas/processos são afetados; urgência = quanto o trabalho está parado agora. Prioridade sai da combinação, não do volume da voz do solicitante.

| Prioridade | Exemplo | Primeira resposta sugerida | Solução alvo sugerida |
|---|---|---:|---:|
| P1 — Crítica | loja/setor inteiro sem operar | 30 min | 4 h |
| P2 — Alta | equipe bloqueada ou processo importante parado | 1 h | 8 h |
| P3 — Média | um usuário com workaround parcial | 4 h | 24 h |
| P4 — Baixa | dúvida, ajuste sem parada | 8 h | 48 h |

Esses tempos são **sugestão de laboratório**, alinhados ao portfólio de triagem. Não são SLA de empresa real. Se configurar SLA no GLPI, registre se o relógio é corrido ou horário comercial; sem essa definição, comparar tempos vira chute.

### Filas e escalonamento

- `Suporte N1`: triagem, reprodução, testes básicos, solução conhecida e comunicação com usuário.
- `Infraestrutura N2`: servidor de impressão, DNS/DHCP, rede, permissões administrativas e causa recorrente.
- `Segurança da Informação`: suspeita de phishing, vazamento, acesso indevido ou bloqueio com sinal de ataque.

Escalonar não é “passar o problema”. O chamado sobe com relato, impacto, testes já feitos, resultados, evidências, hipótese atual e o que se espera do próximo nível.

## Vibe code com defesa em entrevista

A IA pode gerar checklist, modelo de evidência e script pequeno de coleta **somente leitura**. O combinado é:

1. **Prever:** antes de rodar, Bernardo diz o que espera ver e o que cada resultado significaria.
2. **Rodar pequeno:** um comando ou script curto por vez, sem privilégio administrativo se não for necessário.
3. **Quebrar de propósito:** trocar um nome válido por um fictício, parar o serviço no cenário controlado ou simular erro para ver a mensagem real.
4. **Comparar:** resultado obtido × previsão. Se divergir, investigar; não ajustar a explicação para fingir que era esperado.
5. **Explicar sem ler:** fechar o arquivo e explicar entrada, saída, risco e limite do script.
6. **Testar e registrar:** guardar comando, saída relevante, data/hora e conclusão no chamado.

Nenhum script entra no laboratório ou no portfólio sem teste e explicação. Script que apaga arquivo, altera registro, muda DNS, reinicia serviço em massa ou pede senha fica fora. Se Bernardo não souber explicar uma linha, a linha sai ou vira estudo — não vira enfeite.

Exemplo de uso bom na sessão: pedir um roteiro de coleta com `Get-Service Spooler`, `ipconfig /all` e `nslookup`, prever a saída, executar, provocar um nome DNS fictício e registrar a diferença. Exemplo ruim: colar um “script de correção total” que reinicia serviços, limpa caches e altera rede sem saber o que mudou.

## Critério de pronto

A sessão só está pronta quando todos os itens abaixo forem verdadeiros:

- GLPI abriu em `http://127.0.0.1:8080` e a versão foi registrada;
- contas padrão foram tratadas e só há usuários fictícios de laboratório;
- categorias, fila N1 e prioridades foram criadas ou conferidas;
- os três chamados foram abertos, atualizados, solucionados/escalonados e fechados com validação fictícia do solicitante;
- cada chamado tem evidência antes/depois ou justificativa de por que não há print;
- cada solução virou um artigo curto de KB/runbook ou referência ao runbook existente;
- Bernardo consegue explicar, sem ler, diferença entre impacto/urgência, por que cada teste foi feito e quando escalonaria;
- nenhum dado real ou senha apareceu nas evidências;
- `docker compose down` parou o laboratório sem apagar volumes.

Se só instalou e abriu a tela inicial, o status continua **instalado, chamados não executados**. Se só leu os roteiros, continua **não executado**.

## Arquivos desta pasta

- `roteiro-45-60min.md` — sessão única enxuta.
- `chamados/01-spooler-impressao.md`
- `chamados/02-dns-nao-resolve.md`
- `chamados/03-conta-bloqueada-senha.md`
- `modelo-evidencia.md`
- `checklist-execucao.md`
- `perguntas-entrevista.md`
- `docker-compose.yml`
- `.env.example`

## Fontes oficiais consultadas

- Repositório oficial de imagens Docker do GLPI: https://github.com/glpi-project/docker-images
- Exemplo oficial de Compose: https://github.com/glpi-project/docker-images/blob/main/docker-compose.example.yml
- Documentação do Docker Desktop para Windows no repositório oficial do Docker: https://github.com/docker/docs/blob/main/content/manuals/desktop/setup/install/windows-install.md

Consultado em 25/12/2026. Antes de executar, confira se o exemplo oficial e os requisitos do Docker mudaram.
