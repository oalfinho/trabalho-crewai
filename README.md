# CareerCrew AI

## Sobre o projeto

O CareerCrew AI é um assistente de carreira desenvolvido em Python que utiliza a biblioteca CrewAI para auxiliar na busca de oportunidades profissionais, análise de vagas e adaptação de currículos.

O projeto surgiu da necessidade de facilitar a busca por estágios e empregos na área de tecnologia, considerando que pesquisar vagas e adaptar currículos para diferentes empresas pode ser um processo repetitivo e demorado.

A proposta é utilizar agentes de inteligência artificial especializados para automatizar parte desse processo.

## Funcionalidades previstas

- Importação de currículos em PDF, DOCX e TXT.
- Busca de vagas na internet por cargo, empresa e localização.
- Análise dos requisitos das vagas encontradas.
- Avaliação da compatibilidade entre o currículo e a vaga.
- Classificação das oportunidades por compatibilidade.
- Adaptação automática de currículos.
- Identificação de competências que precisam ser desenvolvidas.
- Geração de apresentações profissionais.
- Exportação de currículos em PDF e Word.
- Armazenamento do histórico de pesquisas e análises.

## Tecnologias utilizadas

| Tecnologia | Finalidade |
|---|---|
| Python | Desenvolvimento da aplicação |
| CrewAI | Criação e gerenciamento dos agentes |
| Groq | Integração com modelos de inteligência artificial |
| Tavily | Pesquisa de vagas na internet |
| Streamlit | Interface gráfica |
| SQLite | Armazenamento de dados |
| Pydantic | Estruturação e validação de dados |
| PyMuPDF | Leitura de arquivos PDF |
| Python-docx | Leitura e geração de documentos Word |

## Agentes

O sistema será composto por seis agentes especializados, utilizando o CrewAI para coordenar suas atividades.

| Agente | Responsabilidade |
|---|---|
| Pesquisador | Buscar oportunidades profissionais na internet. |
| Analista de vagas | Identificar requisitos e responsabilidades das vagas encontradas. |
| Analista de compatibilidade | Comparar os requisitos com as informações do currículo. |
| Especialista em currículos | Adaptar o currículo para a oportunidade selecionada. |
| Consultor de carreira | Identificar competências que precisam ser desenvolvidas. |
| Revisor | Verificar a consistência das informações e alterações realizadas. |

## Funcionamento

O usuário importa seu currículo e informa o cargo desejado, a empresa e a localização.

O agente pesquisador utiliza ferramentas de busca na internet para encontrar oportunidades relacionadas aos critérios informados. Em seguida, os demais agentes analisam as vagas e identificam aquelas que apresentam maior compatibilidade com o perfil do usuário.

Após selecionar uma oportunidade, o usuário poderá gerar uma versão adaptada do seu currículo, destacando suas competências e experiências relevantes para aquela vaga.

O sistema não deverá inventar experiências, qualificações ou habilidades que o usuário não possui.

## Fluxo de execução

1. Importação do currículo.
2. Definição do cargo, empresa e localização.
3. Pesquisa de vagas na internet.
4. Análise dos requisitos.
5. Análise de compatibilidade.
6. Seleção da vaga.
7. Adaptação automática do currículo.
8. Revisão das alterações.
9. Exportação do currículo adaptado.

## Utilização do CrewAI

A biblioteca CrewAI é utilizada como principal ferramenta de inteligência artificial do projeto, permitindo que diferentes agentes trabalhem de maneira colaborativa.

O projeto explora os seguintes recursos da biblioteca:

- **Agent:** definição dos agentes e suas responsabilidades.
- **Task:** criação e atribuição de tarefas.
- **Crew:** organização da equipe de agentes.
- **Process:** gerenciamento da ordem de execução das tarefas.
- **Tools:** integração com ferramentas externas.
- **LLM:** configuração dos modelos de linguagem.
- **Context:** compartilhamento de informações entre tarefas.

## Status do projeto

Em desenvolvimento.
