# 🎫 Ticketing System - Microservices Support Platform

A complete microservices-based ticketing system for customer support with Kafka event streaming, PostgreSQL databases, Prometheus monitoring, and Grafana dashboards.

## 🏗️ Architecture

- **Frontend**: React-based web interface
- **Ticket Service**: Ticket creation and management
- **Support Service**: Agent assignment and responses
- **Reporting Service**: Analytics and reports
- **Notification Service**: Kafka event consumer for notifications
- **Kafka**: Event streaming between services
- **PostgreSQL**: Separate databases for ticket and support data
- **Prometheus & Grafana**: Metrics collection and visualization

## 🚀 Services & Ports

| Service | Port | Description |
|---------|------|-------------|
| Frontend | 3000 | Web interface |
| Ticket Service | 8001 | Ticket management API |
| Support Service | 8002 | Agent support API |
| Reporting Service | 8003 | Analytics API |
| Notification Service | 8004 | Notification handler |
| Kafka UI | 8080 | Kafka management |
| Prometheus | 9090 | Metrics collection |
| Grafana | 3001 | Dashboards (admin/admin) |
| Kafka Broker | 9092 | Event streaming |
| Ticket DB | 5432 | PostgreSQL |
| Support DB | 5433 | PostgreSQL |

## 🔧 Quick Start

```bash
# Clone the repository
git clone https://github.com/keronagy25/ticketing-system.git
cd ticketing-system/docker-compose

# Start all services
docker compose -f docker-compose.dev.yml up -d

# Wait for initialization (30 seconds)
sleep 30

# Check status
docker compose -f docker-compose.dev.yml ps
