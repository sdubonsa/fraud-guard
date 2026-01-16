# FraudGuard Frontend

React-based dashboard for fraud analysts to review and manage flagged transactions.

## Features

- Real-time transaction monitoring via WebSockets
- Interactive fraud case review interface
- Transaction risk visualization
- Analyst decision workflow (Approve/Deny)
- Responsive design with Tailwind CSS

## Setup

1. Install dependencies:
```bash
npm install
```

2. Start development server:
```bash
npm run dev
```

3. Build for production:
```bash
npm run build
```

## Project Structure

```
frontend/
├── src/
│   ├── components/       # Reusable UI components
│   │   ├── Dashboard.jsx
│   │   ├── TransactionCard.jsx
│   │   ├── AlertPanel.jsx
│   │   └── ...
│   ├── pages/            # Page components
│   │   ├── Home.jsx
│   │   ├── ReviewQueue.jsx
│   │   └── Analytics.jsx
│   ├── services/         # API & WebSocket clients
│   │   ├── api.js
│   │   └── websocket.js
│   ├── hooks/            # Custom React hooks
│   ├── utils/            # Utility functions
│   ├── App.jsx           # Root component
│   ├── main.jsx          # Entry point
│   └── index.css         # Global styles
├── public/               # Static assets
└── index.html
```

## Available Scripts

- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm run preview` - Preview production build
- `npm run lint` - Run ESLint

## Environment Variables

Create a `.env` file in the frontend directory:

```
VITE_API_URL=http://localhost:8000
VITE_WS_URL=ws://localhost:8000
```
