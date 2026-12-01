# CareerCrew AI

Assistente de carreira desenvolvido em Python com CrewAI, voltado à busca de oportunidades profissionais, análise de compatibilidade e adaptação de currículos.

## Sobre o projeto

O CareerCrew AI surgiu da necessidade de facilitar a busca por estágios e empregos, principalmente na área de tecnologia. Pesquisar vagas, identificar requisitos e adaptar currículos para diferentes empresas são atividades que podem exigir bastante tempo.

O projeto demonstra, na prática, a utilização da biblioteca CrewAI para organizar agentes de inteligência artificial com responsabilidades distintas, ferramentas externas e tarefas que compartilham informações entre si.

## Funcionalidades

- Pesquisa de vagas na internet por cargo, empresa (opcional) e localização.
- Importação de currículos nos formatos PDF, DOCX e TXT.
- Análise dos requisitos e responsabilidades da oportunidade selecionada.
- Cálculo de compatibilidade entre o currículo e os requisitos da vaga.
- Adaptação e revisão do currículo com base nas informações originais.
- Recomendações de aprendizado e plano de estudos de até quatro semanas.
- Exportação do currículo aprovado pelo agente revisor em PDF e Word.
- Histórico de pesquisas e análises armazenado em SQLite.
- Dashboard de compatibilidade e acompanhamento de candidaturas.
- Configuração individual do modelo de linguagem utilizado por cada agente durante a sessão.

## Demonstração da aplicação

As imagens abaixo apresentam a interface do CareerCrew AI em
execução local, utilizando dados fictícios para demonstração.

### Dashboard

Visualização dos indicadores de pesquisas, compatibilidade
e acompanhamento das candidaturas.

![Dashboard](docs/screenshots/01-dashboard.webp)

### Pesquisa de oportunidades

Busca de vagas por cargo, empresa e localização, utilizando
o agente pesquisador integrado à API da Tavily.

![Pesquisa de vagas](docs/screenshots/03-buscar-vagas.webp)

### Análise de compatibilidade

Comparação dos requisitos da oportunidade com as evidências
identificadas no currículo do candidato.

![Compatibilidade](docs/screenshots/05-compatibilidade.webp)

### Adaptação e revisão do currículo

Currículo adaptado pelos agentes, com revisão das informações
e possibilidade de exportação em PDF e Word.

![Currículo revisado](docs/screenshots/06-curriculo-revisado.webp)

### Plano de desenvolvimento profissional

Recomendações de aprendizado e plano de estudos direcionado
às competências exigidas pela oportunidade.

![Plano de estudos](docs/screenshots/07-plano-de-estudos.webp)

## Tecnologias utilizadas

| Tecnologia     | Finalidade                             |
| -------------- | -------------------------------------- |
| Python 3.12    | Desenvolvimento da aplicação           |
| CrewAI         | Criação e orquestração dos agentes     |
| Groq / LiteLLM | Acesso aos modelos de linguagem        |
| Tavily         | Pesquisa de oportunidades na internet  |
| Streamlit      | Interface gráfica e dashboard          |
| SQLite         | Persistência local de dados            |
| Pydantic       | Estruturação e validação das respostas |
| PyMuPDF        | Leitura e geração de PDFs              |
| python-docx    | Leitura e geração de documentos Word   |
| python-dotenv  | Carregamento das variáveis de ambiente |

## Agentes

O sistema utiliza seis agentes especializados, organizados em duas equipes (`Crew`). A primeira realiza a pesquisa de vagas; a segunda analisa a oportunidade escolhida pelo usuário.

| Agente                      | Equipe   | Responsabilidade                                                                       |
| --------------------------- | -------- | -------------------------------------------------------------------------------------- |
| Pesquisador                 | Pesquisa | Consultar a Tavily e selecionar anúncios relevantes.                                   |
| Analista de vagas           | Análise  | Extrair requisitos e responsabilidades da publicação.                                  |
| Analista de compatibilidade | Análise  | Relacionar requisitos a evidências do currículo original.                              |
| Especialista em currículos  | Análise  | Reorganizar e adaptar o currículo, preservando seus fatos.                             |
| Consultor de carreira       | Análise  | Identificar lacunas e propor um plano de estudos.                                      |
| Revisor                     | Análise  | Revisar a adaptação, corrigir inconsistências e aprovar ou rejeitar o currículo final. |

## Fluxo de execução

```mermaid
flowchart TD
    A[Usuário informa critérios] --> B[Equipe de pesquisa]
    B --> C[Pesquisador e ferramenta Tavily]
    C --> D[Resultados da pesquisa]
    D --> E[Usuário seleciona a vaga e importa o currículo]
    E --> F[Autorização para análise]
    F --> G[Analista de vagas]
    G --> H[Analista de compatibilidade]
    H --> I[Especialista em currículos]
    I --> J[Consultor de carreira]
    J --> K[Revisor]
    K --> L[Python valida evidências e calcula compatibilidade]
    L --> M[Registro da análise no SQLite]
    M --> N{Currículo aprovado?}
    N -->|Sim| O[Download PDF e Word]
    N -->|Não| P[Exportação bloqueada]
    M --> Q[Dashboard e histórico]
```

A pesquisa é registrada no banco local antes da análise. A compatibilidade é calculada somente para a oportunidade escolhida. O histórico permite consultar e ordenar análises anteriores por compatibilidade, sem realizar uma nova pesquisa.

## Utilização do CrewAI

| Recurso              | Aplicação no projeto                                                                                                                   |
| -------------------- | -------------------------------------------------------------------------------------------------------------------------------------- |
| `Agent`              | Define o papel, objetivo, contexto e modelo de linguagem de cada agente.                                                               |
| `Task`               | Define instruções, agente responsável e formato esperado da resposta.                                                                  |
| `Crew`               | Organiza os agentes e suas tarefas em equipes independentes.                                                                           |
| `Process.sequential` | Executa as tarefas em ordem sequencial dentro de cada equipe.                                                                          |
| `BaseTool`           | Implementa a ferramenta personalizada `FerramentaPesquisa`, integrada à Tavily.                                                        |
| `LLM`                | Configura os modelos de linguagem utilizados por meio da Groq.                                                                         |
| `context`            | Permite que uma tarefa utilize resultados de tarefas anteriores.                                                                       |
| `guardrail`          | Valida as respostas JSON das cinco tarefas de análise usando Pydantic e permite até duas novas tentativas em caso de formato inválido. |
| `kickoff()`          | Inicia a execução de uma equipe com os dados de entrada.                                                                               |

A equipe de pesquisa retorna índices de oportunidades obtidas pela ferramenta. O Python utiliza esses índices para recuperar os anúncios originais, em vez de aceitar links gerados pelo modelo.

Na equipe de análise, os resultados são estruturados em modelos Pydantic. Os guardrails verificam o formato das respostas, mas não garantem a veracidade das informações geradas pela IA.

## Cálculo de compatibilidade

O agente de compatibilidade identifica evidências no currículo, mas a pontuação é calculada pelo Python, na função `calcular_compatibilidade()` de `models.py`.

- Requisitos obrigatórios possuem peso 2.
- Requisitos desejáveis possuem peso 1.
- Requisitos duplicados por nome ou sem citação localizada na fonte são desconsiderados.
- Uma evidência só é contabilizada se o trecho citado estiver presente no currículo original, após normalização do texto.

```text
Compatibilidade (%) = (soma dos pesos dos requisitos com evidência / soma dos pesos dos requisitos válidos) × 100
```

Por exemplo, em uma vaga que exige Python e Git e considera Docker e AWS desejáveis, um currículo com evidências apenas de Python e Git recebe `(4 / 6) × 100 = 66,7%`.

Quando não existem requisitos válidos, a compatibilidade não é calculada. A pontuação representa uma estimativa de aderência ao anúncio, e não uma probabilidade de contratação.

## Estrutura do projeto

```text
trabalho-crewai/
├── .streamlit/
│   └── config.toml     # Configuração visual e do servidor local
├── agents.py           # Definição dos agentes
├── app.py              # Interface Streamlit
├── config.py           # Variáveis de ambiente e modelos de linguagem
├── crew.py             # Orquestração das equipes
├── dashboard.py        # Indicadores e histórico recente
├── database.py         # Persistência SQLite
├── export.py           # Geração de PDF e DOCX
├── models.py           # Modelos Pydantic e cálculo de compatibilidade
├── resume.py           # Extração do texto dos currículos
├── search.py           # Pesquisa e filtragem de vagas
├── tasks.py            # Tarefas e guardrails
├── tools.py            # Ferramenta personalizada de pesquisa
├── tests/              # Scripts de teste e validação
│   ├── __init__.py
│   ├── teste_llm.py
│   ├── teste_pesquisa.py
│   ├── teste_analise.py
│   ├── teste_guardrail.py
│   ├── teste_normalizacao.py
│   ├── teste_database.py
│   ├── teste_export.py
│   └── teste_nucleo.py
├── .env.example        # Exemplo de configuração das APIs
├── .gitignore
├── requirements.txt
└── README.md
```

## Instalação e execução

### Pré-requisitos

- Python 3.12 (versão utilizada no desenvolvimento e nos testes).
- Git, para clonar o repositório.
- Chaves de API da [Groq](https://console.groq.com/) e da [Tavily](https://tavily.com/).
- Conexão com a internet para a pesquisa e a execução dos agentes.

### 1. Clonar o repositório

```powershell
git clone https://github.com/oalfinho/trabalho-crewai.git
cd trabalho-crewai
```

### 2. Criar o ambiente virtual (Windows / PowerShell)

```powershell
py -3.12 -m venv .venv312
.\.venv312\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip check
```

As versões das dependências diretas estão fixadas no `requirements.txt` com base no ambiente utilizado no desenvolvimento.

### 3. Configurar as APIs

```powershell
Copy-Item .env.example .env
```

Preencha o arquivo `.env` com suas próprias chaves:

```dotenv
GROQ_API_KEY=sua_chave_groq
TAVILY_API_KEY=sua_chave_tavily
LLM_MODEL=groq/openai/gpt-oss-120b
```

Não compartilhe nem envie o arquivo `.env` ao GitHub.

### 4. Iniciar a aplicação

```powershell
python -m streamlit run app.py
```

A interface estará disponível em [http://localhost:8501](http://localhost:8501). O banco de dados será inicializado automaticamente na pasta `data/`.

## Interface

| Página          | Funcionalidade                                                                                |
| --------------- | --------------------------------------------------------------------------------------------- |
| Visão geral     | Indicadores de pesquisas, análises, compatibilidade e candidaturas.                           |
| Buscar vagas    | Pesquisa, seleção da oportunidade e importação do currículo.                                  |
| Minhas análises | Requisitos, evidências, currículo revisado, plano de estudos e acompanhamento da candidatura. |
| Histórico       | Consulta a pesquisas anteriores e análises salvas.                                            |
| Configurações   | Verificação da presença das chaves e escolha dos modelos por agente.                          |

## Testes

Os scripts estão organizados na pasta `tests/`. Execute os comandos abaixo a partir da raiz do projeto, com o ambiente virtual ativado. A execução com `python -m` permite importar os módulos da aplicação sem alterar os arquivos de teste.

Os testes que utilizam Groq ou Tavily exigem chaves válidas e podem consumir a cota das APIs. Alguns scripts são verificações manuais de integração; os testes de banco e exportação utilizam assertivas e diretórios temporários.

| Comando                              | Finalidade                                                                     |
| ------------------------------------ | ------------------------------------------------------------------------------ |
| `python -m tests.teste_llm`          | Verificar a comunicação com a Groq.                                            |
| `python -m tests.teste_pesquisa`     | Testar a equipe de pesquisa com a Tavily.                                      |
| `python -m tests.teste_analise`      | Executar a equipe de análise com dados fictícios.                              |
| `python -m tests.teste_guardrail`    | Verificar a aceitação de JSON válido e a rejeição de respostas inválidas.      |
| `python -m tests.teste_normalizacao` | Conferir a normalização de textos.                                             |
| `python -m tests.teste_database`     | Testar operações e integridade do banco em um diretório temporário.            |
| `python -m tests.teste_export`       | Testar a geração, paginação e salvamento de documentos.                        |
| `python -m tests.teste_nucleo`       | Executar o fluxo integrado pelo terminal, com persistência e exportação local. |

## Privacidade e limitações

- A aplicação foi desenvolvida para execução local e uso individual, sem autenticação de usuários.
- O texto do currículo é enviado à Groq para análise mediante autorização na interface. Os critérios de pesquisa são enviados à Tavily.
- O SQLite armazena os resultados das análises localmente, sem criptografia. Os arquivos de configuração privada, banco e exportações estão excluídos do versionamento pelo `.gitignore`.
- A busca não confirma se as vagas continuam abertas. Páginas de anúncios podem incluir conteúdos de outras oportunidades.
- Modelos de linguagem podem interpretar requisitos de maneira incorreta, gerar resultados diferentes entre execuções ou introduzir informações não sustentadas pelo currículo original.
- Guardrails e verificações textuais reduzem alguns erros, mas não garantem precisão semântica ou factual. O usuário deve revisar o currículo antes de enviá-lo a uma empresa.
- PDFs digitalizados sem texto extraível não são suportados. O limite de upload é de 10 MB.
- O funcionamento depende da disponibilidade, dos modelos e dos limites de uso das APIs externas.

## Referências

- [Documentação do CrewAI](https://docs.crewai.com/)
- [Documentação da Groq](https://console.groq.com/docs/)
- [Documentação da Tavily](https://docs.tavily.com/)
- [Documentação do Streamlit](https://docs.streamlit.io/)
