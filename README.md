# FraudGuard - Real-Time Fraud Detection System

A Human-in-the-Loop (HITL) fraud detection system with real-time streaming and AI-powered risk scoring.

## 🏗️ Architecture

This is a monorepo containing:
- **Backend**: Python FastAPI service with Kafka consumption and MongoDB persistence
- **Frontend**: React dashboard for fraud analysts

## 🚀 Tech Stack

- **Backend**: Python 3.11+, FastAPI, aiokafka
- **Frontend**: React, Vite, Tailwind CSS
- **Streaming**: Apache Kafka
- **Database**: MongoDB Atlas (with Vector Search)
- **Communication**: WebSockets for real-time updates
- **Deployment**: Railway.app

## 📋 Prerequisites

- Python 3.11+
- Node.js 18+
- Docker & Docker Compose (for local development)
- MongoDB Atlas account
- Kafka cluster (Confluent Cloud or local)

## 🛠️ Local Development Setup

### 1. Clone the repository
```bash
git clone <repository-url>
cd fraud-guard
```

### 2. Start local infrastructure (Kafka + MongoDB)
```bash
docker-compose up -d
```

### 3. Backend Setup
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your configuration
uvicorn app.main:app --reload
```

### 4. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

## 📁 Project Structure

```
fraud-guard/
├── backend/
│   ├── app/
│   │   ├── api/          # API endpoints
│   │   ├── core/         # Core configuration
│   │   ├── models/       # Data models
│   │   ├── services/     # Business logic
│   │   └── main.py       # FastAPI entry point
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── components/   # React components
│   │   ├── pages/        # Page components
│   │   ├── services/     # API & WebSocket clients
│   │   └── App.jsx       # Root component
│   ├── package.json
│   └── vite.config.js
├── docker-compose.yml
└── README.md
```

## 🔄 Service Responsibilities

### Producer Service
- Simulates transaction generation
- Publishes JSON transactions to Kafka

### Consumer/API Service
- Consumes Kafka messages asynchronously
- Performs AI/rule-based risk scoring
- Persists transactions to MongoDB
- Emits flagged transactions via WebSockets

### UI Dashboard
- Real-time fraud alerts
- Analyst review interface
- Approve/deny flagged transactions

## 🚢 Deployment (Railway.app)

Each service is deployed separately:
- Backend: `railway up` from `/backend`
- Frontend: `railway up` from `/frontend`

See `railway.json` for deployment configuration.

## 🔐 Environment Variables

See `.env.example` files in respective directories for required configuration.

## 📝 License

See [LICENSE](LICENSE) file for details.

## 🤝 Contributing

Contributions are welcome! Please read our contributing guidelines before submitting PRs.
