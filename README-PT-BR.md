# 🛡️ DevSecOps Security Scanner Platform

**Plataforma de Análise Automatizada de Vulnerabilidades em Dependências para Ambientes de Produção**

[![Python](https://img.shields.io/badge/Python-3.11-blue)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115.5-green)](https://fastapi.tiangolo.com/)
[![Docker](https://img.shields.io/badge/Docker-ready-blue)](https://www.docker.com/)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Security](https://img.shields.io/badge/security-API%20Key%20%2B%20Rate%20Limit-success)]()

---

## 📋 Índice

- [🔥 O Problema](#-o-problema)
- [💡 A Solução](#-a-solução)
- [🏗️ Arquitetura do Sistema](#️-arquitetura-do-sistema)
- [⚙️ Tecnologias Utilizadas](#️-tecnologias-utilizadas)
- [🔒 Segurança Integrada](#-segurança-integrada)
- [📦 Estrutura do Projeto](#-estrutura-do-projeto)
- [🚀 Como Executar](#-como-executar)
- [📊 Exemplos de Uso](#-exemplos-de-uso)
- [📄 Relatórios Exportáveis](#-relatórios-exportáveis)
- [🧪 Testes Realizados](#-testes-realizados)
- [📈 Roadmap e Melhorias Futuras](#-roadmap-e-melhorias-futuras)
- [📝 Licença](#-licença)
- [🤝 Contato](#-contato)

---

## 🔥 O Problema

**85% das violações de segurança em aplicações modernas são causadas por dependências de terceiros desatualizadas ou vulneráveis.**  
Times de desenvolvimento frequentemente não possuem visibilidade sobre quais bibliotecas estão comprometidas até que um incidente ocorra. Ferramentas comerciais são caras, complexas e muitas vezes não se integram ao fluxo de trabalho ágil.

---

## 💡 A Solução

A **DevSecOps Security Scanner Platform** é uma solução **open-source**, **leve** e **containerizada** que automatiza a detecção de vulnerabilidades em dependências de projetos **Python** e **Node.js**.

### Principais diferenciais:
- **Execução isolada em containers Docker** – sem poluir o ambiente local.
- **Processamento assíncrono** com filas Redis – escalável e resiliente.
- **Relatórios profissionais** em PDF, Excel e SQL – prontos para apresentação a stakeholders.
- **Segurança embutida** – autenticação, rate limiting e containers não-root.
- **Pronto para CI/CD** – pode ser integrado a pipelines GitHub Actions, GitLab CI, etc.

---

## 🏗️ Arquitetura do Sistema
┌─────────────┐ ┌─────────────┐ ┌─────────────┐
│ Cliente │─────▶│ API │─────▶│ Redis │
│ (curl/UI) │◀─────│ (FastAPI) │◀─────│ (Fila) │
└─────────────┘ └─────────────┘ └─────────────┘
│ │
▼ ▼
┌─────────────┐ ┌─────────────┐
│ PostgreSQL │ │ Worker │
│ (Resultados)│ │ (RQ) │
└─────────────┘ └─────────────┘
│
▼
┌─────────────┐
│ Scanners │
│ safety/npm │
└─────────────┘

text

### Fluxo de Execução:

1. **Cliente** envia `POST /scan` com a URL do repositório e uma **API Key**.
2. **API** valida a chave, cria um registro no banco com `status = "pending"` e enfileira o job no **Redis**.
3. **Worker** (RQ) consome o job:
   - Atualiza o status para `"running"`.
   - Clona o repositório em um diretório temporário.
   - Executa os scanners apropriados (`safety` para Python, `npm audit` para Node.js).
   - Coleta vulnerabilidades, normaliza severidades e extrai descrições/recomendações.
   - Atualiza o status para `"completed"` e armazena o resultado no **PostgreSQL**.
4. **Cliente** consulta `GET /scan/{id}` para obter o relatório detalhado.
5. **Relatórios exportáveis** (PDF, Excel, SQL) podem ser baixados via endpoints específicos.

---

## ⚙️ Tecnologias Utilizadas

| Categoria               | Tecnologia                                          | Justificativa                                                                 |
|-------------------------|-----------------------------------------------------|-------------------------------------------------------------------------------|
| **Linguagem**           | Python 3.11                                         | Ecossistema rico para segurança e automação.                                  |
| **Framework API**       | FastAPI                                             | Alto desempenho, documentação automática (Swagger) e suporte a async.         |
| **Banco de Dados**      | PostgreSQL 15                                       | Confiabilidade, suporte a JSON e transações ACID.                             |
| **Fila de Mensagens**   | Redis + RQ                                          | Desacoplamento entre API e Workers, garantindo escalabilidade.                |
| **Containerização**     | Docker + Docker Compose                             | Isolamento total, portabilidade e facilidade de deploy.                       |
| **Scanners**            | `safety` (Python), `npm audit` (Node.js)            | Ferramentas consolidadas e atualizadas constantemente.                        |
| **Geração de Relatórios** | ReportLab (PDF), OpenPyXL (Excel)                  | Saída profissional e personalizável.                                          |
| **Segurança**           | API Key, SlowAPI (Rate Limiting), Containers não-root | Proteção contra acessos indevidos e abusos.                                   |

---

## 🔒 Segurança Integrada

A plataforma foi desenvolvida seguindo princípios de **DevSecOps**, com segurança incorporada desde a concepção:

| Camada                   | Implementação                                                                 |
|--------------------------|-------------------------------------------------------------------------------|
| **Autenticação**         | API Key obrigatória em todos os endpoints sensíveis (header `x-api-key`).     |
| **Rate Limiting**        | Limitado a **5 requisições/minuto por IP** (configurável).                    |
| **Containers Hardened**  | Execução com usuário **não-root** (`appuser`), seguindo boas práticas Docker. |
| **Documentação Condicional** | Swagger UI pode ser desabilitada em produção via `ENABLE_DOCS=false`.      |
| **Isolamento de Rede**   | Serviços internos (Redis, PostgreSQL) não expostos à rede externa.            |
| **Timeout e Limites**    | Timeout de 3 minutos para scans e limite de memória de 2GB para o Worker.     |

---

## 📦 Estrutura do Projeto
devsecops-scanner/
├── backend/ # API FastAPI
│ ├── app/
│ │ ├── init.py
│ │ ├── main.py # Endpoints REST e lógica principal
│ │ ├── models.py # Modelos SQLAlchemy (tabela Scan)
│ │ ├── schemas.py # Schemas Pydantic para validação
│ │ ├── database.py # Conexão com PostgreSQL
│ │ ├── config.py # Configurações via variáveis de ambiente
│ │ ├── tasks.py # Enfileiramento de jobs RQ
│ │ ├── reporting.py # Geração de PDF, Excel e SQL
│ │ └── utils/
│ │ └── logger.py # Logger estruturado
│ ├── requirements.txt # Dependências Python
│ └── Dockerfile # Imagem da API (non-root)
├── worker/ # Worker RQ e Scanners
│ ├── worker.py # Consome jobs e atualiza status
│ ├── scanner.py # Lógica dos scanners Python e Node.js
│ ├── requirements.txt # Dependências do Worker
│ ├── Dockerfile # Imagem do Worker (non-root, Git, npm)
│ └── utils/
│ └── logger.py
├── docker-compose.yml # Orquestração dos serviços
├── .env.example # Exemplo de variáveis de ambiente
├── .gitignore # Arquivos ignorados pelo Git
└── README.md # Este arquivo

text

---

## 🚀 Como Executar

### Pré-requisitos

- **Docker** (versão 20.10+)
- **Docker Compose** (versão 2.0+)
- **Git** (opcional, para clonar o repositório)

### Passo a Passo

1. **Clone o repositório:**
   ```bash
   git clone https://github.com/seu-usuario/devsecops-scanner.git
   cd devsecops-scanner
Configure as variáveis de ambiente (opcional):

bash
cp .env.example .env
# Edite o arquivo .env com suas próprias chaves, se desejar.
Suba os containers:

bash
docker compose up --build -d
Acesse a documentação interativa (se ENABLE_DOCS=true):

text
http://localhost:8000/docs
Execute um scan de exemplo (NodeGoat):

bash
curl -X POST http://localhost:8000/scan \
  -H "Content-Type: application/json" \
  -H "x-api-key: dev-secure-key-change-in-prod" \
  -d '{"repo_url": "https://github.com/OWASP/NodeGoat"}'
Consulte o resultado (substitua 1 pelo ID retornado):

bash
curl -H "x-api-key: dev-secure-key-change-in-prod" \
  http://localhost:8000/scan/1 | jq .
Baixe relatórios em PDF/Excel:

PDF: http://localhost:8000/scan/1/export/pdf

Excel: http://localhost:8000/scan/1/export/xlsx

📊 Exemplos de Uso
Requisição com Autenticação (API Key)
bash
curl -X POST http://localhost:8000/scan \
  -H "Content-Type: application/json" \
  -H "x-api-key: dev-secure-key-change-in-prod" \
  -d '{"repo_url": "https://github.com/psf/requests"}'
Resposta (202 Accepted)
json
{
  "id": 1,
  "repo_url": "https://github.com/psf/requests",
  "status": "pending",
  "created_at": "2026-04-21T22:52:48.061157Z",
  "updated_at": null,
  "result": null,
  "error_message": null
}
Resultado Final (GET /scan/1)
json
{
  "id": 1,
  "status": "completed",
  "result": {
    "vulnerabilities": [
      {
        "id": "NPM-adm-zip",
        "package": "adm-zip",
        "severity": "medium",
        "description": "Arbitrary File Write in adm-zip",
        "fix_recommendation": "Upgrade selenium-webdriver to version 4.43.0 or later. Run `npm audit fix`."
      }
    ],
    "summary": {
      "critical": 11,
      "high": 80,
      "medium": 50,
      "low": 0
    }
  }
}
📄 Relatórios Exportáveis
A plataforma gera automaticamente três formatos de relatório:

Formato	Conteúdo	Público-alvo
PDF	Resumo executivo (linguagem simples), tabela de vulnerabilidades, recomendações gerais.	Gestores, equipe de negócio.
Excel	Abas "Resumo" e "Vulnerabilidades" com todos os detalhes técnicos.	Desenvolvedores, analistas de segurança.
SQL	Comandos INSERT/UPDATE prontos para migração entre bancos de dados.	DBAs, engenheiros de dados.
Como acessar:
GET /scan/{id}/export/pdf

GET /scan/{id}/export/xlsx

GET /scan/{id}/export/sql

Todos os endpoints de exportação também exigem autenticação via API Key.

🧪 Testes Realizados
Cenário	Resultado Esperado	Status
Requisição sem API Key	401 Unauthorized	✅
Requisição com API Key inválida	401 Unauthorized	✅
Requisição com API Key correta	202 Accepted, scan criado	✅
Rate limiting (6 requisições em 1 minuto)	6ª retorna 429 Too Many Requests	✅
Scan de repositório Python vulnerável	Vulnerabilidades detectadas via safety	✅
Scan do OWASP NodeGoat	141 vulnerabilidades detectadas com descrições e recomendações precisas	✅
Geração de PDF	Arquivo PDF válido com layout profissional	✅
Geração de Excel	Planilha com múltiplas abas e dados corretos	✅
Execução como non-root nos containers	whoami retorna appuser	✅
📈 Roadmap e Melhorias Futuras
Scanners para Python (safety) e Node.js (npm audit)

Relatórios em PDF, Excel e SQL

Autenticação por API Key e Rate Limiting

Containers não-root

SAST (Static Application Security Testing): Integração com Bandit (Python) e ESLint (JavaScript)

Detecção de Segredos: Integração com TruffleHog ou Gitleaks

IaC Scanning: Verificação de arquivos Terraform/CloudFormation com Checkov

Interface Web: Dashboard para visualização interativa dos scans

Webhooks: Notificações para Slack, Discord ou Microsoft Teams

Integração nativa com GitHub Actions / GitLab CI

📝 Licença
Este projeto está licenciado sob a MIT License – veja o arquivo LICENSE para detalhes.

🤝 Contato
Desenvolvido por Otávio Augusto De Souza Tavares
📧 Email: otaviotavaresdev@gmail.com
🔗 LinkedIn: linkedin.com/in/otavioaugustodesouzatavares
🐙 GitHub: https://github.com/OtavioTavaresDev

⭐ Se este projeto foi útil para você, considere dar uma estrela no GitHub! ⭐
