# ATLAS ORBIT

**Distributed Edge Computing and AI Simulation Platform**

> Intelligence Across the Orbital Edge.

ATLAS ORBIT is a functional engineering laboratory for exploring distributed computing, edge AI inference, network resilience and secure workload orchestration across simulated satellite infrastructure.

> **SIMULATION ENVIRONMENT** — All nodes, orbital positions, telemetry, workloads and network conditions are simulated in software. This platform does not represent real satellite hardware, live orbital infrastructure or flight-certified systems.

---

## Architecture

```
frontend/          React + TypeScript + Vite + Tailwind + React Flow
backend/           Python + FastAPI + SQLAlchemy + SQLite
  app/
    api/v1/        REST endpoints (auth, nodes, network, workloads, simulation, inference, events, experiments)
    core/          Config, database, security (JWT + bcrypt)
    models/        SQLAlchemy ORM models
    simulation/    Discrete-event engine, AI inference, Prometheus metrics
    services/      WebSocket broadcaster, simulation loop, seed data
infra/
  prometheus/      Scrape config
  grafana/         Datasource provisioning
docker-compose.yml Full stack: backend + frontend + Prometheus + Grafana
```

---

## Prerequisites

- Python 3.11+ (3.14 tested)
- Node.js 20+
- Docker + Docker Compose (optional, for full stack)

---

## Quick Start (Development)

### Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install --only-binary=:all: -r requirements.txt
pip install "passlib[bcrypt]" "python-jose[cryptography]" "uvicorn[standard]"
uvicorn app.main:app --reload --port 8000
```

API docs: http://localhost:8000/docs  
Metrics: http://localhost:8000/metrics

### Frontend

```bash
cd frontend
npm install
npm run dev
```

UI: http://localhost:5173

### Full Stack (Docker Compose)

```bash
docker-compose up --build
```

| Service    | URL                        |
|------------|----------------------------|
| Frontend   | http://localhost:3000       |
| Backend    | http://localhost:8000       |
| API Docs   | http://localhost:8000/docs  |
| Prometheus | http://localhost:9090       |
| Grafana    | http://localhost:3001       |

---

## Default Credentials

| Service  | Username | Password              |
|----------|----------|-----------------------|
| App      | admin    | atlas-admin-2024      |
| App      | observer | atlas-observer-2024   |
| Grafana  | admin    | atlas-grafana-2024    |

---

## Running Tests

```bash
cd backend
PYTHONPATH=. .venv/bin/pytest tests/ -v
```

14 tests covering: simulation determinism, node lifecycle, all scheduling policies, workload completion, failure/recovery, network partition, AI inference correctness.

---

## Demo: MISSION 001

1. Log in as `admin`
2. Click **▶ Start** in Mission Control
3. Watch the topology — LEO satellites orbit, links activate/deactivate
4. Go to **Workloads** → Deploy several `earth_obs_classification` workloads with different scheduling policies
5. Go to **Edge AI Lab** → Select a node → Run Inference → observe classification results and latency breakdown
6. Go to **Network** → Disable a link or increase packet loss
7. Go to **Satellite Nodes** → Click **Fail** on LEO-ALPHA → watch workloads retry/reschedule in the event stream
8. Click **Restore** → observe recovery
9. Compare inference latency across LEO satellite vs ground station vs cloud node

---

## Simulation Assumptions

- Orbital period: 90 minutes (5400 sim-seconds) for LEO nodes
- Contact windows: simplified angular separation model (not SGP4/TLE propagation)
- Battery drain: proportional to CPU utilization
- Network jitter: Gaussian noise around base latency
- AI model: scikit-learn RandomForest trained on synthetic multispectral feature vectors
- All metrics derive from simulation state — no fabricated values

---

## Known Limitations

- Orbital mechanics are simplified (not physically validated)
- No persistent simulation state across restarts (DB reseeds on first boot)
- Kubernetes adapter: planned (Phase 7)
- Go node agent: planned (Phase 7)
- Multi-operator coordination UI: planned (Phase 6)
- ONNX model integration: planned (Phase 4 extension)

---

## Roadmap

- [ ] Go lightweight node agent with mTLS heartbeat
- [ ] Kubernetes workload adapter
- [ ] Multi-operator network coordination
- [ ] ONNX model runtime integration
- [ ] Experiment comparison analytics UI
- [ ] CSV/JSON experiment export
- [ ] OpenTelemetry tracing
