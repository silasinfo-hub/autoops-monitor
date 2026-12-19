<div align="center">
  <h1>AutoOps Monitor</h1>
  <p><strong>API REST e agente leve para monitoramento de serviços Linux/Windows, checagem de portas/VPN e disparo automático de alertas via webhook.</strong></p>

  <p>
    <img src="https://img.shields.io/badge/Python-3.12+-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python" />
    <img src="https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white" alt="FastAPI" />
    <img src="https://img.shields.io/badge/Docker-2496ED?style=flat-square&logo=docker&logoColor=white" alt="Docker" />
    <img src="https://img.shields.io/badge/Linux-FCC624?style=flat-square&logo=linux&logoColor=black" alt="Linux" />
    <img src="https://img.shields.io/badge/License-MIT-green?style=flat-square" alt="License MIT" />
  </p>
</div>

---

## 📑 Índice
- [Sobre o Projeto](#-sobre-o-projeto)
- [Principais Funcionalidades](#-principais-funcionalidades)
- [Arquitetura](#-arquitetura)
- [Estrutura de Pastas](#-estrutura-de-pastas)
- [Principais Endpoints da API](#-principais-endpoints-da-api)
- [Stack Tecnológica](#-stack-tecnológica)
- [Setup Local](#-setup-local)
- [Variáveis de Ambiente](#-variáveis-de-ambiente)
- [Testes](#-testes)
- [Roadmap](#-roadmap)
- [Licença](#-licença)

---

## 💡 Sobre o Projeto

O **AutoOps Monitor** foi projetado para reduzir o tempo de detecção de falhas em ambientes de infraestrutura e suporte técnico. Ele combina uma **API em FastAPI** com **agentes de coleta leves** que verificam saúde de hosts, unidades `systemd`, portas TCP/UDP, túneis VPN e latência de rede — disparando alertas estruturados via webhook antes que o incidente vire indisponibilidade generalizada.

---

## ✨ Principais Funcionalidades

- [x] **Coleta de telemetria de host:** CPU, memória, disco, load average e uptime em Linux (e suporte a agentes em Windows)
- [x] **Verificação de serviços e conectividade:** status de unidades `systemd`, testes de porta/socket e latência de endpoints/VPN
- [x] **Motor de regras e cooldown:** limiares configuráveis com janela de deduplicação para evitar *alert storm*
- [x] **Disparo de webhooks:** envio assíncrono para Discord, Slack, Teams ou endpoints HTTP customizados com payload assinado
- [x] **API autodocumentada:** contratos validados com Pydantic v2 e documentação interativa em `/docs`
- [x] **Execução containerizada:** pronto para subir com Docker Compose ou rodar como serviço `systemd`
- [ ] **Histórico em time-series (PostgreSQL / TimescaleDB)** (em desenvolvimento)
- [ ] **Integração bidirecional com filas de chamados** (planejado)

---

## 🏗️ Arquitetura

O sistema separa ingestão, avaliação e notificação em componentes independentes:

- **Agente Coletor (`agent/`):** script Python de baixo consumo que envia heartbeats e métricas periódicas via HTTPS/API Key.
- **API de Ingestão & Controle (`app/`):** FastAPI com validação Pydantic, autenticação por token/API Key, agendamento de checks ativos e gerenciamento de alvos.
- **Avaliador de Alertas (`services/alerter.py`):** compara leituras contra políticas de severidade (`INFO`, `WARNING`, `CRITICAL`) e aplica controle de repetição.
- **Dispatcher de Webhooks (`services/webhooks.py`):** fila assíncrona com retry exponencial e timeout controlado.

---

## 📁 Estrutura de Pastas

```text
autoops-monitor/
├── app/
│   ├── api/
│   │   └── v1/
│   │       ├── routes_agents.py     # Registro e heartbeat de agentes
│   │       ├── routes_checks.py     # Checagens de portas, VPN e HTTP
│   │       └── routes_alerts.py     # Regras e histórico de alertas
│   ├── core/
│   │   ├── config.py                # Configurações via pydantic-settings
│   │   └── security.py              # Validação de API Key / Bearer
│   ├── schemas/                     # Contratos de entrada e saída
│   ├── services/
│   │   ├── prober.py                # Testes TCP, ICMP/latência e systemd
│   │   └── webhooks.py              # Envio assíncrono com retry
│   └── main.py                      # Instância FastAPI e healthcheck
├── agent/
│   └── collector.py                 # Agente leve para Linux/Windows
├── deploy/
│   └── autoops-agent.service        # Unit file exemplo para systemd
├── tests/                           # Testes unitários e de integração
├── .env.example                     # Modelo de variáveis de ambiente
├── Dockerfile                       # Build da API
├── docker-compose.yml               # Orquestração local
└── README.md
```
