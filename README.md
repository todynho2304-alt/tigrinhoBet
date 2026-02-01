# tigrinhoBet

Bot de análise diária de jogos com ingestão de dados, modelagem (Elo + Poisson), cards e alertas.

## Stack
- Python 3.11
- FastAPI
- PostgreSQL
- Alembic
- APScheduler
- Docker Compose
- Metabase (opcional)

## Como rodar

```bash
cp .env.example .env
```

```bash
docker-compose up --build
```

A API estará em `http://localhost:8000`.

## Endpoints
- `GET /health`
- `GET /today?league=BRASILEIRAO|PREMIER|UCL`
- `GET /match/{fixture_id}`
- `GET /report/today`
- `GET /metrics`
- `GET /files` (lista arquivos de config/docs/examples)
- `GET /files/{category}/{filename}` (download direto)
- `POST /admin/run-job` (header `X-Admin-Token`)

## Fluxo diário (timezone America/Sao_Paulo)
1. Buscar fixtures do dia
2. Coletar stats de times e jogadores
3. Calcular features e probabilidades
4. Persistir no Postgres
5. Gerar cards, relatório e alertas

## Providers e tempo real
- `MockProvider`: gera dados para execução local sem APIs externas
- `ProviderSkeleton`: exemplo de integração com APIs reais via `.env`

Para atualizações em tempo real, configure:
- `PROVIDER_MODE=skeleton`
- `PROVIDER_BASE_URL` e `PROVIDER_API_KEY`
- Intervalo de refresh em `config/global.yaml` (`realtime_refresh_seconds`)

O scheduler roda jobs diários e atualizações contínuas de fixtures ao vivo.

## Disclaimer
Probabilidade não é garantia. Este sistema gera análises informativas e não realiza apostas automáticas.

## Exemplos
Veja `examples/` para respostas de `/today` e `/match/{id}`.

## Metabase
Veja `docs/metabase_queries.sql` para queries iniciais.
