# FraudGuard Backend

FastAPI-based backend service for real-time fraud detection.

## Features

- Asynchronous Kafka consumer
- Real-time risk scoring
- MongoDB persistence with transactions
- WebSocket support for live updates
- RESTful API endpoints

## Setup

1. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Configure environment:
```bash
cp .env.example .env
# Edit .env with your settings
```

4. Run the server:
```bash
uvicorn app.main:app --reload
```

## API Documentation

Once running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Project Structure

```
backend/
├── app/
│   ├── api/              # API route handlers
│   ├── core/             # Configuration & settings
│   ├── models/           # Pydantic models
│   ├── services/         # Business logic
│   │   ├── kafka_consumer.py
│   │   ├── fraud_detector.py
│   │   └── websocket_manager.py
│   ├── db/               # Database utilities
│   └── main.py           # Application entry point
├── tests/                # Test suite
├── models/               # ML model artifacts
└── requirements.txt
```
