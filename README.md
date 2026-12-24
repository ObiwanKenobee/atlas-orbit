# 🛰️ ATLAS ORBIT
### A Distributed Edge Computing and AI Simulation Platform

**Compute at the edge. Intelligence everywhere. Resilience by design.**

[![Project Status](https://img.shields.io/badge/Status-Active%20Development-16a085?style=flat-square)](#project-status)
[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Go](https://img.shields.io/badge/Go-1.22%2B-00ADD8?style=flat-square&logo=go&logoColor=white)](https://go.dev/)
[![React](https://img.shields.io/badge/React-TypeScript-61DAFB?style=flat-square&logo=react&logoColor=black)](https://react.dev/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Docker](https://img.shields.io/badge/Docker-Containerization-2496ED?style=flat-square&logo=docker&logoColor=white)](https://www.docker.com/)
[![License](https://img.shields.io/badge/License-TBD-lightgrey?style=flat-square)](#license)

---

## Overview

**ATLAS ORBIT** is a software-based simulation and experimentation platform for distributed edge computing, artificial intelligence and resilient network infrastructure.

It provides an environment for studying how computational workloads can be distributed across simulated satellite nodes, ground stations, terrestrial edge gateways and centralized cloud infrastructure.

The platform explores how intelligent systems behave when computing resources are constrained, communication links become unreliable, network conditions change and individual nodes fail.

Rather than treating computing as something that happens exclusively in centralized data centers, ATLAS ORBIT investigates a distributed model in which computation and intelligence operate closer to where information originates.

### The central engineering question

> How can intelligent workloads be securely and efficiently executed across distributed computing infrastructure when connectivity, processing capacity, bandwidth and energy are constrained?

## Vision

To create an accessible engineering laboratory for exploring the future of distributed space computing, edge intelligence and autonomous infrastructure.

ATLAS ORBIT brings together:

- Distributed systems engineering.
- Satellite edge computing.
- Artificial intelligence and machine learning.
- Network simulation.
- Workload orchestration.
- Cybersecurity and trusted computing.
- Fault tolerance and resilience engineering.
- Infrastructure monitoring and observability.

The project is designed for engineers, developers, researchers and students interested in understanding and experimenting with these emerging technological systems.

---

## Core Capabilities

| Capability | Description |
|---|---|
| Orbital Mission Control | Interactive monitoring of the simulated distributed network. |
| Satellite Node Management | Create, configure and monitor simulated computing nodes. |
| Network Simulation | Model latency, bandwidth, jitter, packet loss and intermittent connectivity. |
| Workload Orchestration | Schedule computational workloads across available nodes. |
| Containerized Execution | Simulate deployments and optionally execute approved workloads locally through Docker. |
| Edge AI Laboratory | Execute local machine-learning inference on distributed workloads. |
| Network Resilience | Inject failures, observe system degradation and evaluate recovery. |
| Secure Communications | Experiment with authentication, workload integrity and operator permissions. |
| Multi-Operator Coordination | Explore resource sharing across independently managed networks. |
| Observability | Monitor infrastructure health, network performance and workload execution. |
| Experiment Analytics | Compare scheduling policies and evaluate reproducible experiments. |

---

## System Architecture

ATLAS ORBIT follows a modular architecture separating the user interface, API, simulation engine, node runtime, AI workloads and infrastructure observability.

```mermaid
flowchart TB
    U["Engineering User"]
    UI["Mission Control Interface<br/>React + TypeScript"]
    API["Control Plane<br/>FastAPI"]
    
    subgraph SIM["Simulation and Intelligence"]
        ENGINE["Discrete-Event Simulation Engine"]
        SCHED["Distributed Workload Scheduler"]
        AI["Edge AI Inference"]
        NETWORK["Network and Failure Simulator"]
    end

    subgraph NODES["Distributed Computing Environment"]
        SAT1["Satellite Node 01"]
        SAT2["Satellite Node 02"]
        SAT3["Satellite Node 03"]
        GS["Ground Stations"]
        EDGE["Edge Gateway"]
        CLOUD["Cloud Processing Node"]
    end

    subgraph OBS["Observability and Persistence"]
        PROM["Prometheus"]
        GRAF["Grafana"]
        DB["PostgreSQL / SQLite"]
        LOG["Structured Logs and Events"]
    end

    U --> UI
    UI <--> API
    API <--> ENGINE
    ENGINE <--> SCHED
    ENGINE <--> NETWORK
    SCHED <--> AI
    SCHED --> NODES
    NODES --> PROM
    ENGINE --> DB
    ENGINE --> LOG
    PROM --> GRAF
    API --> UI
```

### Architectural layers

**1. Mission Control**

Provides the primary interface for controlling simulations, inspecting network topology and observing system performance.

**2. Control Plane**

Manages node registration, configuration, workload requests, scheduling policies, authentication and simulation controls.

**3. Simulation Engine**

Models distributed node behavior, communication links, resource consumption, workload execution and failure scenarios.

**4. Node Runtime**

Represents independently managed computing resources, including satellite nodes, ground stations, edge gateways and cloud infrastructure.

**5. AI and Workload Runtime**

Supports computational tasks, local AI inference and optional containerized execution.

**6. Observability**

Collects system metrics, execution events, logs and experiment results.

---

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React, TypeScript, Vite |
| UI | Tailwind CSS, shadcn/ui |
| Visualization | React Flow, Recharts |
| API | Python, FastAPI, Pydantic |
| Node Agents | Go |
| Simulation | Python, NumPy |
| Machine Learning | scikit-learn, ONNX Runtime (planned integration) |
| Database | SQLite, PostgreSQL |
| Containers | Docker, Docker Compose |
| Orchestration | Kubernetes (optional integration) |
| Metrics | Prometheus |
| Dashboards | Grafana |
| Communication | REST, WebSockets, optional gRPC |
| Security | TLS, mutual TLS, Ed25519 signatures, RBAC |

Dependencies and versions will be pinned as the implementation evolves.

---

## Platform Modules

### 01. Orbital Mission Control

A central operations interface displaying:

- Total simulated nodes.
- Online, offline and degraded nodes.
- Active communication links.
- Running and pending workloads.
- Network latency and throughput.
- CPU and memory utilization.
- Simulated energy consumption.
- AI inference performance.
- Active failures and recovery events.

### 02. Satellite Node Management

Configure simulated computing nodes with:

- Processing capacity.
- Memory and storage.
- Network interfaces.
- Power budgets.
- Simulated battery levels.
- Operational health.
- Workload assignments.
- Network ownership.

Supported node categories:

- LEO computing satellites.
- Ground stations.
- Edge gateways.
- Cloud processing nodes.

### 03. Network Simulation

Experiment with:

- Variable latency.
- Bandwidth constraints.
- Network jitter.
- Packet loss.
- Intermittent connectivity.
- Network partitions.
- Communication recovery.
- Simulated contact windows.

A configurable simulation engine makes it possible to examine how network conditions affect workload placement and execution.

### 04. Distributed Workload Orchestration

Evaluate scheduling strategies:

1. Round-robin scheduling.
2. Least-loaded-node scheduling.
3. Resource-aware scheduling.
4. Latency-aware scheduling.
5. Network-aware scheduling.
6. Deadline-aware scheduling.
7. Semantic-aware scheduling.

Each scheduling decision should include its rationale, resource constraints and predicted operational impact.

### 05. Edge AI Laboratory

Demonstrate local intelligence through an Earth-observation-inspired classification workload.

Initial sample categories:

- Vegetation.
- Water.
- Urban surfaces.
- Cloud cover.

The inference pipeline records:

- Input observations.
- Predicted classification.
- Confidence score.
- Model version.
- Processing node.
- Inference duration.
- Resource consumption.

The laboratory also explores semantic prioritization: determining which information should receive priority when communication capacity is limited.

### 06. Resilience Engineering

Inject controlled failures:

- Satellite node failure.
- Ground-station failure.
- Container crash.
- Network interruption.
- High latency.
- Packet loss.
- Network partition.
- Processing timeout.

Evaluate recovery mechanisms:

- Workload retries.
- Rescheduling.
- Alternate-node execution.
- Checkpoint and recovery where implemented.
- Queue persistence.
- Communication restoration.

### 07. Security and Trust

Explore experimental security controls:

- Authenticated node registration.
- Role-based access control.
- Mutual TLS.
- Signed workload manifests.
- Workload integrity verification.
- Audit logging.
- Operator isolation.
- Secure configuration management.

### 08. Observability and Analytics

Monitor:

- Node availability.
- Network performance.
- Workload execution.
- Inference latency.
- Resource utilization.
- Data transmission volume.
- Failure detection.
- Recovery duration.

Prometheus and Grafana provide infrastructure monitoring and visualization.

---

## Research and Experimentation

ATLAS ORBIT is intended to be an experimental environment for investigating practical questions in distributed computing.

Potential research directions include:

| Research area | Example question |
|---|---|
| Edge Intelligence | When should computation happen locally rather than centrally? |
| Semantic Communications | Which information should be prioritized under constrained bandwidth? |
| Distributed Scheduling | How should workloads be allocated across resource-constrained nodes? |
| Network Resilience | How can workloads survive intermittent connectivity? |
| Energy-Aware Computing | How should workload placement account for limited energy budgets? |
| Secure Interoperability | How can separate operators collaborate without compromising their boundaries? |
| AI Optimization | How do model size and inference requirements affect edge deployment? |

### Research inspiration

The project draws inspiration from research in satellite edge computing, semantic-aware information processing and distributed network coordination.

One relevant researcher is [Dr. Xiaojian Wang](https://xiaojian-wang.github.io/research).

His research provides useful directions for exploring intelligent satellite computing, information prioritization and resource-aware networking.

This project is an independent engineering initiative. It does not imply affiliation, endorsement or collaboration with Dr. Wang or his research group.

---

## Demonstration: Mission 001

### Distributed Earth Observation and Intelligent Downlink

The initial demonstration models a small distributed computing network consisting of:

- Three simulated LEO computing nodes.
- Two ground stations.
- One terrestrial edge gateway.
- One cloud processing node.
- Multiple communication links.
- Synthetic Earth-observation samples.
- A local AI classification model.

### Experiment sequence

1. Initialize the distributed network.
2. Register the computing nodes.
3. Establish simulated communication links.
4. Submit observation-processing workloads.
5. Execute AI inference at the edge.
6. Introduce bandwidth constraints.
7. Compare FIFO and semantic-aware scheduling.
8. Inject a satellite node failure.
9. Observe workload recovery or failure.
10. Restore network connectivity.
11. Collect performance metrics.
12. Export experiment results.

### Evaluation metrics

- Mean execution latency.
- P95 execution latency.
- Workload completion rate.
- Deadline success rate.
- Network throughput.
- Data transmission volume.
- CPU and memory utilization.
- AI inference duration.
- Failure detection time.
- Recovery duration.

All results must originate from the simulation engine or actual local execution environment.

---

## Project Structure

Proposed repository organization:

```text
atlas-orbit/
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── features/
│   │   │   ├── mission-control/
│   │   │   ├── network-topology/
│   │   │   ├── nodes/
│   │   │   ├── workloads/
│   │   │   ├── edge-ai/
│   │   │   ├── resilience/
│   │   │   ├── security/
│   │   │   └── experiments/
│   │   ├── hooks/
│   │   ├── services/
│   │   ├── types/
│   │   └── app/
│   └── package.json
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── database/
│   │   ├── security/
│   │   ├── telemetry/
│   │   └── main.py
│   ├── tests/
│   └── requirements.txt
│
├── simulation/
│   ├── engine/
│   ├── network/
│   ├── orbital/
│   ├── scheduling/
│   ├── workloads/
│   ├── failures/
│   └── scenarios/
│
├── node-agent/
│   ├── cmd/
│   ├── internal/
│   ├── api/
│   └── go.mod
│
├── ai/
│   ├── models/
│   ├── datasets/
│   ├── inference/
│   └── evaluation/
│
├── infrastructure/
│   ├── docker/
│   ├── prometheus/
│   ├── grafana/
│   └── kubernetes/
│
├── experiments/
│   ├── mission-001/
│   └── scenarios/
│
├── docs/
│   ├── architecture.md
│   ├── api-reference.md
│   ├── security.md
│   ├── simulation-model.md
│   └── user-guide.md
│
├── scripts/
├── docker-compose.yml
├── .env.example
├── .gitignore
├── LICENSE
└── README.md
```

The structure may evolve as implementation progresses.

---

## Getting Started

### Prerequisites

Recommended development environment:

- Python 3.11 or later.
- Node.js 20 or later.
- Go 1.22 or later.
- Docker Engine.
- Docker Compose.
- Git.

Optional:

- Kubernetes via kind or Minikube.
- Prometheus.
- Grafana.

### Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/atlas-orbit.git

cd atlas-orbit
```

### Configure the environment

```bash
cp .env.example .env
```

Review the environment variables before running the application.

Never commit secrets or credentials.

### Start the platform

When the Docker Compose configuration is implemented:

```bash
docker compose up --build
```

### Development mode

The backend and frontend can also be run independently using their respective development scripts.

Backend example:

```bash
cd backend

python -m venv .venv

source .venv/bin/activate

pip install -r requirements.txt
```

Frontend example:

```bash
cd frontend

npm install

npm run dev
```

Run the available tests:

```bash
pytest
```

```bash
go test ./...
```

```bash
npm test
```

These commands assume the corresponding project configuration and scripts have been implemented.

---

## Project Roadmap

| Phase | Milestone | Status |
|---|---|---|
| 01 | Core application and Mission Control | Planned |
| 02 | Satellite nodes and network simulation | Planned |
| 03 | Distributed workload orchestration | Planned |
| 04 | Edge AI inference | Planned |
| 05 | Failure injection and recovery | Planned |
| 06 | Security and multi-operator coordination | Planned |
| 07 | Observability and experimentation | Planned |
| 08 | Kubernetes integration and advanced research | Planned |

The initial priority is a reproducible local simulation that can run without access to actual satellite infrastructure.

---

## Engineering Scope and Limitations

ATLAS ORBIT is a software simulation and experimentation platform.

It does not currently represent:

- Actual satellite deployment.
- Real-time orbital tracking.
- Flight-qualified software.
- Live satellite communication.
- Spacecraft hardware control.
- Validated orbital mechanics.
- Certified aerospace cybersecurity.

Orbital positioning, network behavior, telemetry, resource constraints and operational events are simulated unless explicitly identified as actual local execution or externally sourced measurements.

Simulation assumptions must be documented so that experiments remain interpretable and reproducible.

---

## Contributing

Contributions are welcome from developers, engineers, researchers and students interested in:

- Distributed systems.
- Aerospace software.
- Edge computing.
- Artificial intelligence.
- Network engineering.
- Cybersecurity.
- Simulation and modelling.
- Infrastructure observability.

### Contribution workflow

1. Fork the repository.
2. Create a feature branch.
3. Implement and test your contribution.
4. Document architectural changes.
5. Submit a pull request with a clear description.

Suggested branch naming:

```text
feature/network-simulation
feature/edge-ai-inference
feature/workload-scheduler
feature/resilience-engine
fix/node-health-monitoring
```

For substantial changes, open an issue first to discuss the design.

---

## Project Principles

ATLAS ORBIT is guided by:

- **Scientific integrity:** distinguish measured behavior from simulation.
- **Engineering discipline:** build reliable and testable systems.
- **Openness:** encourage collaboration and knowledge sharing.
- **Security:** consider trust and resilience throughout the architecture.
- **Reproducibility:** make experiments understandable and repeatable.
- **Practical learning:** prioritize working systems over impressive claims.

---

## Acknowledgements and Research

This project is independently developed and informed by public research and open-source technologies in distributed computing, aerospace systems, AI and network engineering.

Research inspiration:

- [Dr. Xiaojian Wang — Research](https://xiaojian-wang.github.io/research)
- [FastAPI](https://fastapi.tiangolo.com/)
- [Docker](https://www.docker.com/)
- [Kubernetes](https://kubernetes.io/)
- [Prometheus](https://prometheus.io/)
- [Grafana](https://grafana.com/)
- [ONNX Runtime](https://onnxruntime.ai/)

---

## License

A license has not yet been selected. Until a license is added, do not assume the repository is available for unrestricted reuse or redistribution.

---

<div align="center">

# ATLAS ORBIT

**Compute at the edge. Intelligence everywhere. Resilience by design.**

*Exploring the architecture of distributed intelligence beyond centralized computing.*

</div>
