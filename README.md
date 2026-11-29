
# 📊 EJFlow — Dashboard de Gestão e Análise de Projetos

**Python | Streamlit | FastAPI | MySQL | Docker | Pytest | GitHub Actions**

---

## 📌 1. Sobre o projeto

O EJFlow é uma aplicação web voltada ao gerenciamento e acompanhamento de empresas e seus projetos, permitindo centralizar informações gerenciais, visualizar indicadores de desempenho e apoiar a tomada de decisões.

Inicialmente desenvolvido com foco em Banco de Dados, o projeto evoluiu para uma solução que integra conceitos e boas práticas de Engenharia de Software, incluindo:

- Arquitetura em camadas;
- Desenvolvimento de API REST;
- Separação de responsabilidades;
- Refatoração de código;
- Autenticação e autorização;
- Testes automatizados;
- Integração contínua (CI);
- Conteinerização com Docker;
- Persistência de dados.

O objetivo é disponibilizar uma aplicação organizada, modular, testável e de fácil manutenção, proporcionando maior eficiência no gerenciamento e na análise das informações.

---

## 🎯 2. Funcionalidades

- Dashboard interativo com gráficos, filtros e indicadores de desempenho.
- Gerenciamento de empresas, projetos, clientes e membros.
- Acompanhamento de sprints e tarefas.
- Operações de cadastro, consulta, atualização e exclusão, conforme as permissões disponíveis.
- Associação de membros a projetos.
- Acompanhamento das demandas dos clientes.
- Análise de indicadores de desempenho (KPIs).
- Auditoria da qualidade dos dados.
- Autenticação de usuários.
- Controle de acesso baseado em perfis.
- Comunicação entre frontend e backend por API REST.
- Documentação interativa da API.

---

## 🛠️ 3. Tecnologias utilizadas

| Tecnologia | Finalidade |
|---|---|
| Python 3.11 | Linguagem de programação |
| Streamlit | Desenvolvimento do frontend |
| FastAPI | Desenvolvimento da API REST |
| Uvicorn | Servidor ASGI |
| Pydantic | Validação e serialização de dados |
| MySQL 8.0 | Sistema gerenciador de banco de dados |
| MySQL Connector | Comunicação com o banco de dados |
| Pandas | Manipulação e análise de dados |
| NumPy | Processamento numérico |
| Plotly | Visualização interativa de dados |
| Requests | Comunicação HTTP |
| Docker | Conteinerização da aplicação |
| Docker Compose | Orquestração dos serviços |
| Pytest | Testes automatizados |
| Pytest-Mock | Simulação de dependências |
| Pytest-Cov | Análise de cobertura de código |
| HTTPX | Suporte aos testes da API |
| Git | Controle de versão |
| GitHub | Hospedagem e colaboração |
| GitHub Actions | Integração contínua |

---

## 🏗️ 4. Arquitetura do sistema

O EJFlow utiliza uma arquitetura que separa a interface do usuário, as regras de processamento e o armazenamento de dados.

A aplicação é organizada em três serviços independentes, integrados por uma rede interna gerenciada pelo Docker Compose.

```mermaid
flowchart TD
    U["Usuário / Navegador"] --> F["Frontend - Streamlit"]
    F -->|API REST / HTTP| B["Backend - FastAPI"]
    B --> D["Camada de acesso a dados"]
    D --> M[("Banco de dados - MySQL")]
    M --> V[("Volume persistente")]
    S["Swagger UI"] --> B
```

### 4.1. Componentes da arquitetura

| Serviço | Responsabilidade | Porta |
|---|---|---|
| Frontend | Interface e interação com o usuário | 8503 |
| Backend | API REST, validação, autenticação e processamento | 8000 |
| Banco de dados | Armazenamento e gerenciamento dos dados | 3306 (interna) |

### 4.2. Frontend

O frontend foi desenvolvido utilizando Streamlit, sendo responsável por:

- Apresentação dos dashboards;
- Exibição de gráficos e indicadores;
- Interação com os usuários;
- Formulários de gerenciamento;
- Aplicação de filtros;
- Comunicação com a API REST.

### 4.3. Backend

O backend foi desenvolvido utilizando FastAPI e é responsável por:

- Disponibilização dos endpoints REST;
- Processamento das requisições;
- Validação dos dados;
- Autenticação e autorização;
- Comunicação com a camada de acesso a dados;
- Disponibilização dos indicadores de desempenho;
- Tratamento de erros.

### 4.4. Banco de dados

O MySQL é responsável pelo armazenamento persistente das informações utilizadas pela aplicação.

A comunicação com o banco é centralizada na camada de acesso a dados, contribuindo para a separação de responsabilidades.

### 4.5. Refatoração e organização do código

A evolução do projeto buscou melhorar a organização interna da aplicação, reduzindo o acoplamento e facilitando sua manutenção.

Entre as práticas utilizadas, destacam-se:

- Separação entre frontend, backend e persistência;
- Modularização do código;
- Centralização das operações de acesso a dados;
- Reutilização de componentes;
- Injeção de dependências;
- Reutilização de conexões por meio de um pool de conexões;
- Separação das responsabilidades de autenticação e autorização;
- Melhoria da testabilidade.

Essas práticas contribuem para uma arquitetura mais organizada, permitindo que novas funcionalidades sejam incorporadas com menor impacto sobre os componentes existentes.

---

## 📁 5. Estrutura do repositório

A seguir, são apresentados os principais arquivos e diretórios do projeto.

```text
dashboard_EJFlow/
│
├── .github/
│   └── workflows/          # Integração contínua
│
├── .streamlit/             # Configurações do Streamlit
│
├── backend/
│   ├── api.py              # API REST
│   └── data_access.py      # Camada de acesso a dados
│
├── frontend/
│   └── app.py              # Aplicação Streamlit
│
├── sql/
│   └── init_mock_data.sql  # Inicialização do banco
│
├── tests/                  # Testes automatizados
│
├── .dockerignore           # Exclusões do contexto Docker
├── .env.example            # Modelo de variáveis de ambiente
├── .gitignore              # Arquivos ignorados pelo Git
├── Dockerfile              # Construção da imagem Docker
├── compose.yaml            # Orquestração da aplicação
├── compose.test.yaml       # Ambiente de banco para testes
├── diagnostico_mysql.py    # Diagnóstico de conexão
├── pytest.ini              # Configurações do Pytest
├── requirements.txt        # Dependências da aplicação
├── requirements-dev.txt    # Dependências de desenvolvimento
└── README.md               # Documentação do projeto
```

---

## 🗄️ 6. Banco de dados

O projeto utiliza MySQL como Sistema Gerenciador de Banco de Dados Relacional (SGBDR).

O modelo contempla as seguintes entidades:

| Entidade | Descrição |
|---|---|
| empresas | Informações das empresas |
| clientes | Dados dos clientes |
| projetos | Informações dos projetos |
| membros | Integrantes das empresas |
| demanda | Relacionamento entre clientes e projetos |
| sprints | Ciclos de desenvolvimento |
| tarefas | Atividades dos projetos |
| admins | Usuários administradores |
| membro_projeto | Associação de membros aos projetos |

### 6.1. Inicialização

O arquivo:

```text
sql/init_mock_data.sql
```

é responsável pela inicialização do banco de dados de demonstração.

O script é executado automaticamente pelo MySQL quando o diretório de dados é inicializado pela primeira vez.

### 6.2. Persistência dos dados

Os dados são armazenados em um volume Docker denominado:

```text
mysql_data
```

Dessa forma, as informações permanecem armazenadas mesmo após a parada ou recriação dos contêineres.

---

## 🚀 7. Instalação e execução

A execução por meio do Docker Compose é a forma recomendada para utilizar o EJFlow, pois permite reproduzir o ambiente de execução sem instalar individualmente todas as dependências.

### 7.1. Pré-requisitos

Antes de iniciar, instale:

- [Git](https://git-scm.com/downloads)
- [Docker Desktop](https://www.docker.com/products/docker-desktop/)

Também é possível utilizar Docker Engine com Docker Compose V2.

Não é necessário instalar Python ou MySQL diretamente na máquina para executar a aplicação conteinerizada.

### 7.2. Clonar o repositório

Abra um terminal e execute:

```bash
git clone https://github.com/thamiryscb/dashboard_EJFlow.git
```

Acesse a pasta do projeto:

```bash
cd dashboard_EJFlow
```

### 7.3. Configurar as variáveis de ambiente

Crie o arquivo `.env` utilizando o arquivo `.env.example` como referência.

No Windows (PowerShell):

```powershell
Copy-Item .env.example .env
```

No Linux ou macOS:

```bash
cp .env.example .env
```

Configure as variáveis de ambiente:

```dotenv
MYSQL_DATABASE=projeto_banco_de_dados
MYSQL_USER=ejflow
MYSQL_PASSWORD=sua_senha_segura
MYSQL_ROOT_PASSWORD=outra_senha_segura
```

Mantenha as demais variáveis previstas no arquivo `.env.example`.

**Importante:** o arquivo `.env` contém configurações sensíveis e não deve ser enviado ao GitHub.

### 7.4. Validar a configuração do Docker Compose

Com o Docker em execução, utilize:

```bash
docker compose config --quiet
```

Caso nenhuma mensagem de erro seja apresentada, a configuração foi validada.

### 7.5. Construir e iniciar a aplicação

Execute:

```bash
docker compose up -d --build
```

Esse comando realiza:

- Construção das imagens necessárias;
- Instalação das dependências;
- Criação da rede interna;
- Criação do volume persistente;
- Inicialização do MySQL;
- Inicialização do backend;
- Inicialização do frontend.

### 7.6. Verificar os serviços

```bash
docker compose ps
```

Os serviços esperados são:

| Serviço | Função |
|---|---|
| db | Banco de dados MySQL |
| backend | API REST FastAPI |
| frontend | Aplicação Streamlit |

O Docker Compose utiliza verificações de saúde e dependências entre os serviços para controlar sua inicialização.

### 7.7. Acessar a aplicação

Após a inicialização dos serviços, utilize os seguintes endereços:

| Recurso | Endereço |
|---|---|
| Dashboard EJFlow | http://localhost:8503 |
| Swagger UI | http://localhost:8000/docs |
| ReDoc | http://localhost:8000/redoc |
| Health Check | http://localhost:8000/health |
| OpenAPI | http://localhost:8000/openapi.json |

Para acessar funcionalidades protegidas, utilize uma conta cadastrada no banco de dados.

Consulte o script de inicialização e a implementação da autenticação para verificar os usuários de demonstração disponíveis.

---

## 🔌 8. API REST

A API REST foi desenvolvida utilizando FastAPI, permitindo a comunicação entre o frontend e o backend por meio de requisições HTTP.

A API utiliza o formato JSON para troca de informações e modelos Pydantic para validação dos dados.

### 8.1. Principais endpoints

| Método | Endpoint | Descrição |
|---|---|---|
| GET | `/health` | Verificar disponibilidade da API |
| POST | `/auth/login` | Realizar autenticação |
| PATCH | `/auth/senhas/{tipo_usuario}/{usuario_id}` | Definir ou alterar senha |
| DELETE | `/auth/senhas/{tipo_usuario}/{usuario_id}` | Revogar senha |
| GET | `/projetos` | Consultar projetos |
| GET | `/sprints` | Consultar sprints |
| GET | `/sprints/{projeto_id}` | Consultar sprints de um projeto |
| GET | `/tarefas` | Consultar tarefas |
| GET | `/tarefas/{tarefa_id}` | Consultar tarefa específica |
| GET | `/demandas` | Consultar demandas |
| GET | `/dados` | Consultar dados normalizados |
| GET | `/analytics` | Consultar indicadores |
| GET | `/analytics/sprints` | Consultar métricas das sprints |
| GET | `/qualidade` | Consultar qualidade dos dados |
| GET / POST | `/admins` | Consultar ou cadastrar administradores |
| GET / POST | `/membro-projeto` | Consultar ou criar associações |
| POST | `/empresas` | Cadastrar empresas |
| POST | `/membros` | Cadastrar membros |

A tabela apresenta uma seleção dos endpoints. A documentação completa pode ser consultada pelo Swagger.

### 8.2. Documentação Swagger

A documentação interativa está disponível em:

http://localhost:8000/docs

Por meio do Swagger, é possível:

- Visualizar os endpoints disponíveis;
- Consultar os métodos HTTP;
- Verificar os parâmetros das requisições;
- Visualizar os modelos de dados;
- Executar requisições;
- Verificar os códigos de resposta;
- Testar funcionalidades da API.

---

## 🔐 9. Autenticação e autorização

O sistema possui mecanismos de autenticação e autorização para controlar o acesso às funcionalidades.

A autenticação utiliza tokens assinados com HMAC-SHA256, com validade de 24 horas.

Para acessar endpoints protegidos, o token deve ser enviado no cabeçalho da requisição:

```http
Authorization: Bearer <token>
```

### 9.1. Perfis de acesso

| Perfil | Responsabilidade |
|---|---|
| Administrador | Administração global do sistema |
| Chefe | Gerenciamento de recursos e membros da empresa |
| Membro | Acompanhamento dos projetos e tarefas associados |
| Cliente | Acompanhamento dos projetos vinculados às suas demandas |

As permissões específicas são determinadas pelas regras implementadas em cada endpoint.

Algumas consultas possuem autenticação opcional na implementação atual.

### 9.2. Segurança

Entre as práticas relacionadas à segurança, destacam-se:

- Controle de acesso baseado em perfis;
- Validação das requisições;
- Autenticação baseada em tokens;
- Utilização de variáveis de ambiente;
- Separação entre os serviços;
- Restrição da exposição direta do banco de dados;
- Exclusão de credenciais do controle de versão.

Para utilização em produção, recomenda-se configurar um segredo `AUTH_SECRET` forte, repassá-lo ao serviço backend no Docker Compose, revisar as políticas de acesso, configurar HTTPS e revisar as origens CORS permitidas.

---

## 🐳 10. Conteinerização com Docker

A aplicação foi conteinerizada utilizando Docker e Docker Compose, com o objetivo de garantir a reprodução do ambiente e facilitar a instalação, execução e manutenção do sistema.

### 10.1. Serviços conteinerizados

#### Frontend

Responsável pela execução da interface Streamlit.

#### Backend

Responsável pela execução da API REST desenvolvida com FastAPI.

#### Banco de dados

Responsável pela execução do MySQL e pelo armazenamento persistente das informações.

### 10.2. Comunicação entre os contêineres

Os serviços utilizam uma rede interna gerenciada pelo Docker Compose.

```mermaid
flowchart LR
    U["Navegador"] -->|8503| F["Container Frontend"]
    F -->|8000| B["Container Backend"]
    B -->|3306| D[("Container MySQL")]
    D --> V[("Volume mysql_data")]
```

Dentro da rede Docker, o frontend se comunica com o backend pelo endereço:

```text
http://backend:8000
```

O backend acessa o banco de dados utilizando o hostname:

```text
db
```

O banco de dados principal não possui porta publicada diretamente no host na configuração atual.

### 10.3. Health Checks

As verificações de saúde permitem acompanhar a disponibilidade dos serviços.

A inicialização respeita as dependências configuradas:

1. Inicialização do banco de dados;
2. Verificação da disponibilidade do MySQL;
3. Inicialização do backend;
4. Verificação da disponibilidade da API;
5. Inicialização do frontend.

Essa organização reduz problemas relacionados à inicialização de serviços que ainda não estão disponíveis.

### 10.4. Benefícios da conteinerização

- Padronização do ambiente de execução;
- Isolamento dos serviços;
- Portabilidade;
- Instalação simplificada;
- Gerenciamento centralizado das dependências;
- Facilidade de manutenção;
- Reprodução do ambiente de desenvolvimento;
- Persistência dos dados.

---

## ✅ 11. Validação da conteinerização

Para verificar a integração e o funcionamento da aplicação conteinerizada, podem ser realizados os seguintes procedimentos.

### 11.1. Verificar os contêineres

```bash
docker compose ps
```

Esse comando permite verificar o estado dos serviços e dos health checks configurados.

### 11.2. Verificar os logs

```bash
docker compose logs
```

Para acompanhar os logs em tempo real:

```bash
docker compose logs -f
```

Para consultar um serviço específico:

```bash
docker compose logs frontend
docker compose logs backend
docker compose logs db
```

### 11.3. Validar a API

Acesse:

http://localhost:8000/health

Esse endpoint permite verificar a disponibilidade do backend.

### 11.4. Validar o frontend

Acesse:

http://localhost:8503

Verifique:

- Carregamento da interface;
- Visualização dos gráficos;
- Disponibilidade dos indicadores;
- Funcionamento dos filtros;
- Autenticação;
- Operações de gerenciamento permitidas.

### 11.5. Validar o banco de dados

Execute:

```bash
docker compose exec db mysql -u ejflow -p projeto_banco_de_dados
```

Informe a senha configurada no arquivo `.env`.

No console MySQL, execute:

```sql
SHOW TABLES;
```

Também é possível consultar os registros:

```sql
SELECT * FROM empresas;
SELECT * FROM projetos;
SELECT COUNT(*) FROM tarefas;
```

Ajuste o nome do usuário e do banco caso tenha alterado as configurações de ambiente.

### 11.6. Validar a integração entre os serviços

Realize uma operação de cadastro ou atualização permitida pelo sistema.

Em seguida:

1. Verifique a alteração no dashboard;
2. Consulte os dados pela API;
3. Confirme a alteração no MySQL.

Esse procedimento permite verificar a comunicação entre frontend, backend e banco de dados.

### 11.7. Validar a persistência

Cadastre um registro de demonstração e execute:

```bash
docker compose down
```

Em seguida, reinicie os serviços:

```bash
docker compose up -d
```

Verifique se o registro permanece disponível.

A preservação dos registros após a recriação dos contêineres permite validar o funcionamento do volume persistente.

---

## 🧪 12. Testes automatizados

O projeto utiliza Pytest para implementação e execução de testes automatizados.

Os testes são organizados em diferentes categorias, permitindo avaliar componentes isolados e a integração entre as partes do sistema.

| Categoria | Objetivo |
|---|---|
| Unitários | Validar funções e componentes isolados |
| Integração | Verificar a comunicação entre componentes |
| API | Validar endpoints e respostas HTTP |
| Autenticação | Verificar autenticação e controle de acesso |

### 12.1. Configurar o ambiente de testes

Para executar os testes localmente, recomenda-se Python 3.11.

Crie um ambiente virtual:

```bash
python -m venv .venv
```

Ative o ambiente virtual.

Windows (PowerShell):

```powershell
.\.venv\Scripts\Activate.ps1
```

Linux ou macOS:

```bash
source .venv/bin/activate
```

Instale as dependências:

```bash
python -m pip install -r requirements.txt
python -m pip install -r requirements-dev.txt
```

### 12.2. Testes unitários

```bash
python -m pytest -m unit
```

Os testes unitários verificam componentes isolados, incluindo funções de processamento e validação.

O uso de mocks permite simular dependências externas durante os testes.

### 12.3. Banco de dados exclusivo para testes

O projeto possui um arquivo Docker Compose específico:

```text
compose.test.yaml
```

Para iniciar o banco de testes:

```bash
docker compose -f compose.test.yaml up -d --wait
```

Verifique o serviço:

```bash
docker compose -f compose.test.yaml ps
```

O ambiente utiliza um banco isolado, evitando interferências nos dados da aplicação principal.

| Configuração | Valor |
|---|---|
| Host | 127.0.0.1 |
| Porta | 3307 |
| Banco | ejflow_test |
| Usuário | ejflow_test |
| Senha de teste | ejflow_test |

O banco de testes utiliza armazenamento temporário, permitindo maior isolamento e reprodução dos cenários de teste.

Confira as fixtures e configurações do projeto antes de executar os testes que utilizam o banco.

Caso seja necessário configurar manualmente as variáveis no PowerShell:

```powershell
$env:MYSQL_HOST = '127.0.0.1'
$env:MYSQL_PORT = '3307'
$env:MYSQL_DATABASE = 'ejflow_test'
$env:MYSQL_USER = 'ejflow_test'
$env:MYSQL_PASSWORD = 'ejflow_test'
```

### 12.4. Testes de integração

```bash
python -m pytest -m integration
```

### 12.5. Testes da API

```bash
python -m pytest -m api
```

### 12.6. Testes de autenticação

```bash
python -m pytest -m auth
```

### 12.7. Executar todos os testes

Com o ambiente de testes devidamente configurado:

```bash
python -m pytest
```

Para uma saída mais detalhada:

```bash
python -m pytest -v
```

### 12.8. Cobertura de código

Para analisar a cobertura:

```bash
python -m pytest --cov=backend --cov-report=term-missing
```

Para gerar um relatório HTML:

```bash
python -m pytest --cov=backend --cov-report=html
```

O relatório estará disponível em:

```text
htmlcov/index.html
```

### 12.9. Encerrar o ambiente de testes

```bash
docker compose -f compose.test.yaml down
```

---

## 🔄 13. Integração contínua (CI)

O projeto utiliza GitHub Actions como ferramenta de integração contínua.

As configurações dos workflows estão localizadas em:

```text
.github/workflows/
```

A integração contínua tem como objetivos:

- Automatizar verificações do projeto;
- Facilitar a execução dos testes;
- Identificar problemas nas alterações;
- Reduzir a introdução de regressões;
- Apoiar a manutenção da qualidade do código;
- Auxiliar o desenvolvimento colaborativo.

Os gatilhos, etapas e resultados dos workflows podem ser consultados na aba:

[GitHub Actions — EJFlow](https://github.com/thamiryscb/dashboard_EJFlow/actions)

---

## ⚙️ 14. Comandos úteis

| Comando | Descrição |
|---|---|
| `docker compose config --quiet` | Validar configurações |
| `docker compose up -d --build` | Construir e iniciar os serviços |
| `docker compose ps` | Verificar os contêineres |
| `docker compose logs` | Consultar os logs |
| `docker compose logs -f` | Acompanhar os logs em tempo real |
| `docker compose restart` | Reiniciar os serviços |
| `docker compose stop` | Parar os serviços |
| `docker compose start` | Iniciar serviços existentes |
| `docker compose down` | Remover os contêineres |
| `docker compose down -v` | Remover os contêineres e volumes |

**Atenção:** o comando `docker compose down -v` remove os volumes e pode excluir permanentemente os dados armazenados no MySQL.

Utilize esse comando apenas quando desejar reinicializar completamente o ambiente e após realizar os backups necessários.

---

## 🔧 15. Solução de problemas

| Problema | Possível solução |
|---|---|
| Docker não está disponível | Verifique se o Docker Desktop está em execução |
| Banco de dados não inicia | Verifique as variáveis de ambiente e os logs |
| Banco não apresenta estado saudável | Verifique as credenciais e o script SQL |
| Backend não inicia | Verifique a disponibilidade do MySQL |
| Dashboard não carrega | Verifique os logs do frontend e do backend |
| Porta já está em uso | Libere a porta correspondente |
| Alterações nas dependências não aparecem | Reconstrua as imagens com `--build` |
| Erro de conexão durante os testes | Verifique o banco de testes e suas configurações |
| Alteração da senha no `.env` não funciona | Verifique as credenciais existentes no volume MySQL |

Para reconstruir a aplicação:

```bash
docker compose up -d --build
```

Para investigar problemas:

```bash
docker compose ps
docker compose logs
```

---

## 📈 16. Boas práticas de Engenharia de Software

Durante o desenvolvimento do EJFlow, foram incorporadas práticas relacionadas à organização, qualidade e manutenção de software.

| Prática | Benefício |
|---|---|
| Modularização | Organização e reutilização do código |
| Separação de responsabilidades | Redução do acoplamento |
| API REST | Independência entre frontend e backend |
| Refatoração | Melhoria da estrutura interna |
| Validação de dados | Maior consistência das informações |
| Autenticação | Controle de acesso ao sistema |
| Testes automatizados | Identificação de falhas e regressões |
| Mocks | Isolamento de dependências durante os testes |
| Integração contínua | Automatização das verificações |
| Conteinerização | Padronização e reprodução do ambiente |
| Versionamento | Controle das alterações |
| Documentação | Facilidade de utilização e manutenção |

---

## 🤝 17. Contribuição

Para contribuir com o projeto, clone o repositório:

```bash
git clone https://github.com/thamiryscb/dashboard_EJFlow.git
```

Crie uma branch para sua alteração:

```bash
git checkout -b feature/nova-funcionalidade
```

Realize as alterações necessárias e execute os testes correspondentes.

Adicione os arquivos modificados:

```bash
git add .
```

Crie um commit:

```bash
git commit -m "feat: adiciona nova funcionalidade"
```

Envie a branch:

```bash
git push -u origin feature/nova-funcionalidade
```

Por fim, abra um Pull Request no GitHub para revisão e integração das alterações.

Não versione credenciais, arquivos `.env`, ambientes virtuais ou artefatos temporários.

---

## 🎓 18. Contexto acadêmico

O EJFlow foi desenvolvido em um contexto acadêmico, integrando conhecimentos das áreas de Banco de Dados e Engenharia de Software.

O projeto contempla conceitos relacionados a:

- Modelagem de bancos de dados relacionais;
- Desenvolvimento de aplicações web;
- Desenvolvimento de APIs REST;
- Arquitetura de software;
- Refatoração de código;
- Segurança e controle de acesso;
- Testes automatizados;
- Integração contínua;
- Conteinerização;
- Visualização e análise de dados.

A evolução do sistema demonstra a integração desses conhecimentos na construção de uma aplicação modular, organizada e preparada para futuras melhorias.

---

## 👥 19. Desenvolvimento

Projeto desenvolvido no contexto acadêmico da Universidade Federal do Rio Grande do Norte (UFRN).

**Áreas de estudo:** Banco de Dados e Engenharia de Software.

**Repositório oficial:**

https://github.com/thamiryscb/dashboard_EJFlow

---

**EJFlow — Gestão, análise de dados e Engenharia de Software em uma única aplicação.**
