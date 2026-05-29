# Banking AI Agent — Microservices

> Hệ thống hỗ trợ khách hàng ngân hàng thông minh, được xây dựng theo kiến trúc microservices với AI Agent pipeline 6-node.

---

## Architecture Overview

![Architecture Diagram](architecture.png)

```
                        ┌─────────────────────────────────────────────────────┐
                        │                  Docker Compose                     │
                        │                                                     │
  ┌──────────┐   HTTP   │  ┌─────────────┐   HTTP   ┌──────────────────────┐ │
  │   User   │─────────►│  │  Frontend   │─────────►│    API Gateway       │ │
  │ (Browser)│          │  │  Streamlit  │          │      FastAPI          │ │
  └──────────┘          │  │  :8501      │          │      :8000            │ │
                        │  └─────────────┘          └──────────┬───────────┘ │
                        │      public_net                       │             │
                        │  ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─  │ gRPC        │
                        │                        internal_net   │             │
                        │                    ┌──────────────────▼───────────┐ │
                        │                    │     Intent Service           │ │
                        │                    │     gRPC / Python            │ │
                        │                    │     :50051                   │ │
                        │                    └──────────────────────────────┘ │
                        └─────────────────────────────────────────────────────┘
                                    │ (external HTTP)           │ (external HTTP)
                         ┌──────────▼──────────┐   ┌───────────▼──────────────┐
                         │   Ollama Server      │   │   Finetuned LLM Server   │
                         │   gpt-oss:20b        │   │   Llama 3.1 LoRA         │
                         │   Google Colab       │   │   Google Colab           │
                         │   (via Pinggy)       │   │   (via Pinggy)           │
                         └─────────────────────┘   └──────────────────────────┘
```

### Network Isolation

| Network | Services | Purpose |
|---|---|---|
| `banking_public_net` | frontend, api-gateway | External-facing traffic |
| `banking_internal_net` | api-gateway, intent-service | Internal gRPC only |

---

## Prerequisites

- **Docker** ≥ 24.x
- **Docker Compose** ≥ 2.x (`docker compose` plugin, not `docker-compose`)
- **2 Google Colab sessions** (one for Finetuned Server, one for Ollama Server)
- **Pinggy** SSH tunnels (free tier: `ssh -p 443 -R0:localhost:<port> qr@a.pinggy.io`)

---

## Setup

### Step 1 — Start the Finetuned Server on Google Colab

> ℹ️ **Note:** Thư mục chứa model finetune và các script bổ trợ (`model_best/`, `configs/inference.yaml`, `scripts/inference.py`, v.v.) được lấy từ bài **Lab 2**. Nếu chưa có các file này, bạn có thể tải về từ repository Lab 2 tại đây: [fine_tuning-intent_classify-banking77](https://github.com/vinh-code/fine_tuning-intent_classify-banking77.git).

1. **Chuẩn bị file trên Google Drive (Bắt buộc trước khi chạy Colab):**
   * Truy cập Google Drive cá nhân của bạn.
   * Tạo một thư mục mới nằm ở thư mục gốc (My Drive) với tên chính xác là: **`banking-intent-unsloth`**
   * Tải toàn bộ các thư mục và file sau từ bài Lab 2 lên thư mục `banking-intent-unsloth` vừa tạo:
     * 📁 `model_best/` (thư mục chứa các file LoRA adapter)
     * 📁 `configs/` (chứa file `inference.yaml`)
     * 📁 `scripts/` (chứa file `inference.py`)
     * 📁 `sample_data/` (chứa file `label_map.json`)
2. Open **`colab_notebooks/Finetuned_Server.ipynb`** in Google Colab.
3. Run all cells — this loads the **Llama 3.1 LoRA** fine-tuned model and starts an HTTP server on port **8081**.
4. In a Colab terminal cell, run the Pinggy tunnel:
   ```bash
   ssh -p 443 -R0:localhost:8081 qr@a.pinggy.io
   ```
5. Copy the generated URL (e.g. `https://abcde.a.free.pinggy.link`).
6. Paste it into `.env` as `FINETUNED_BASE_URL`.

---

### Step 2 — Start the Ollama Server on Google Colab

1. Open **`colab_notebooks/Ollama_Server.ipynb`** in a **second** Colab session.
2. Run all cells — this pulls the `gpt-oss:20b` model and starts Ollama on port **11434**.
3. In a Colab terminal cell, run the Pinggy tunnel:
   ```bash
   ssh -p 443 -R0:localhost:11434 qr@a.pinggy.io
   ```
4. Copy the generated URL (e.g. `https://fghij.a.free.pinggy.link`).
5. Paste it into `.env` as `OLLAMA_BASE_URL`.

---

### Step 3 — Configure `.env`

Edit the root `.env` file with your two Pinggy URLs:

```dotenv
FINETUNED_BASE_URL=https://abcde.a.free.pinggy.link   # <- your URL from Step 1
OLLAMA_BASE_URL=https://fghij.a.free.pinggy.link       # <- your URL from Step 2
LLM_MODEL=gpt-oss:20b
```

> ⚠️ **Important:** Pinggy free-tier URLs rotate every session. You must update `.env` each time you restart the Colab notebooks.

---

### Step 4 — Generate gRPC Code (Intent Service)

The Intent Service uses Protocol Buffers / gRPC. The stubs are auto-generated during `docker compose build`, but you can also generate them manually:

```bash
cd intent_service
make
# or manually:
# python -m grpc_tools.protoc -I. --python_out=. --grpc_python_out=. intent_service.proto
```

---

## Build and Run

From the **project root** (`banking-service/`):

```bash
docker compose up --build
```

To run in detached mode:

```bash
docker compose up --build -d
```

Services will be available at:

| Service | URL |
|---|---|
| 🖥️ Frontend (Streamlit) | http://localhost:8501 |
| ⚙️ API Gateway (FastAPI) | http://localhost:8000 |
| 🔗 Intent Service (gRPC) | localhost:50051 |

---

## API Endpoints

All endpoints are served by the **API Gateway** (FastAPI) at `http://localhost:8000`.

### `GET /health`

Returns service health status.

```bash
curl http://localhost:8000/health
```

**Response:**
```json
{
  "status": "ok",
  "timestamp": "2026-05-28T15:00:00.000Z"
}
```

---

### `GET /config`

Returns the current runtime configuration.

```bash
curl http://localhost:8000/config
```

**Response:**
```json
{
  "llm_model": "gpt-oss:20b",
  "intent_service_host": "intent-service",
  "intent_service_port": 50051
}
```

---

### `POST /run-agent`

Runs the full AI Agent workflow for a customer message.

```bash
curl -X POST http://localhost:8000/run-agent \
  -H "Content-Type: application/json" \
  -d '{"message": "Tôi bị mất thẻ ngân hàng, cần hỗ trợ gấp"}'
```

**Response:**
```json
{
  "final_action": "escalate",
  "final_reply": "Dạ, em hiểu tình huống của anh/chị. Em sẽ chuyển ngay vấn đề này đến bộ phận chuyên trách...",
  "trace": {
    "intent": {
      "intent": "card_lost",
      "confidence": 0.97,
      "reason": "Customer explicitly states lost card"
    },
    "priority": {
      "level": "HIGH"
    },
    "draft": { ... },
    "review": { ... }
  }
}
```

**Action values:**

| Value | Meaning |
|---|---|
| `reply` | Agent responds directly to the customer |
| `escalate` | Ticket escalated to human agent |
| `ask_more` | Agent asks clarifying questions |

---

## Container Descriptions

| Container | Image | Role |
|---|---|---|
| `banking-frontend` | `./frontend` | Streamlit chat UI — serves the user interface on port 8501 |
| `api-gateway` | `./api-gateway` | FastAPI orchestrator — runs the 6-node AI Agent pipeline |
| `intent-service` | `./intent_service` | gRPC microservice — classifies customer intent using the fine-tuned Llama 3.1 model |

---

## Testing

### Health Check

```bash
curl http://localhost:8000/health
```

### Send a Message via `curl`

```bash
curl -X POST http://localhost:8000/run-agent \
  -H "Content-Type: application/json" \
  -d '{"message": "Chuyển tiền không thành công, tài khoản vẫn bị trừ tiền"}'
```

### Python Client

```python
# client.py — run from anywhere with: python client.py
import requests

BASE = "http://localhost:8000"

def chat(message: str) -> None:
    resp = requests.post(f"{BASE}/run-agent", json={"message": message}, timeout=180)
    data = resp.json()
    print(f"\n[Action] {data['final_action'].upper()}")
    print(f"[Reply]  {data['final_reply']}")
    print(f"[Trace]  {data.get('trace', {})}\n")

if __name__ == "__main__":
    chat("Tôi bị mất thẻ ngân hàng")
    chat("Tỷ giá USD hôm nay là bao nhiêu?")
    chat("Chuyển tiền không thành công")
```

Run:

```bash
python client.py
```

### Direct gRPC Test (Intent Service)

```python
# grpc_test.py
import grpc
import intent_service_pb2
import intent_service_pb2_grpc

channel = grpc.insecure_channel("localhost:50051")
stub = intent_service_pb2_grpc.IntentServiceStub(channel)
response = stub.ClassifyIntent(intent_service_pb2.IntentRequest(message="Tôi bị mất thẻ"))
print(f"Intent: {response.intent}, Confidence: {response.confidence:.2%}")
```

---

## Stop

```bash
docker compose down
```

To also remove volumes and networks:

```bash
docker compose down -v --remove-orphans
```

---

## Project Structure

```
banking-service/
├── .env.example                # Environment variable template
├── .env                        # Pinggy URLs & model config (edit before running, git-ignored)
├── .gitignore
├── docker-compose.yml          # Orchestrates all 3 containers
├── architecture.png            # System architecture diagram
├── README.md                   # This file
│
├── colab_notebooks/            # Google Colab notebooks for external model servers
│   ├── Finetuned_Server.ipynb  # Llama 3.1 LoRA fine-tuned model server
│   └── Ollama_Server.ipynb     # Ollama gpt-oss:20b server
│
├── frontend/                   # Streamlit UI
│   ├── Dockerfile
│   ├── requirements.txt
│   └── interface.py
│
├── api-gateway/                # API Gateway — FastAPI + 6-node AI Agent pipeline
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── run.py                  # Uvicorn entry point
│   ├── proto/
│   │   └── intent_service.proto
│   └── app/
│       ├── main.py             # FastAPI app (/health, /config, /run-agent)
│       ├── agent/
│       │   └── orchestrator.py # Wires 6 nodes into sequential pipeline
│       ├── clients/
│       │   ├── base.py         # Abstract LLM client
│       │   ├── ollama_client.py
│       │   ├── grpc_intent_client.py
│       │   └── intent_grpc/    # Auto-generated gRPC stubs
│       ├── core/
│       │   ├── schemas.py      # Pydantic models
│       │   └── settings.py     # Environment config
│       ├── data/
│       │   └── policies.py     # Banking policy rules
│       └── nodes/
│           ├── intent_node.py     # Node 1: Intent detection (gRPC)
│           ├── priority_node.py   # Node 2: Priority classification
│           ├── policy_node.py     # Node 3: Policy retrieval
│           ├── draft_node.py      # Node 4: Draft response (Ollama LLM)
│           ├── validation_node.py # Node 5: Quality & security check
│           └── router_node.py     # Node 6: Final routing decision
│
└── intent_service/             # gRPC Intent Classifier microservice
    ├── Dockerfile
    ├── requirements.txt
    ├── Makefile                # Generates gRPC Python stubs
    ├── intent_service.proto    # Protocol Buffers definition
    ├── server.py               # gRPC server entry point
    ├── client.py               # gRPC test client
    └── app/
        ├── clients/
        │   ├── base.py
        │   ├── ollama_client.py
        │   └── finetuned_client.py  # HTTP client → Colab Llama 3.1 LoRA
        ├── core/
        │   ├── schemas.py
        │   └── settings.py
        ├── data/
        │   └── policies.py
        └── nodes/
            └── intent_node.py  # Intent classification logic (77 intents)
```

---

<sub>HCMUS · NLP Industry · Lab 3 — Banking AI Agent Microservices</sub>
