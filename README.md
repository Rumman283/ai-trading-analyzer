# AI Trading Analyzer Desktop Platform

Enterprise-grade AI Trading Analyzer that continuously monitors a Quotex chart, extracts candlestick data, analyzes price action and market structure, detects Smart Money Concepts (SMC), and uses GPT-5.5 to reason about trading signals.

## Architecture

This project is built using Clean Architecture, SOLID principles, Dependency Injection, and the Repository Pattern.

### Stack
- **Desktop Container**: Electron (TypeScript)
- **Frontend Dashboard**: Next.js 14, TailwindCSS, React
- **Backend Services**: Python, FastAPI
- **Computer Vision**: OpenCV, Pillow, NumPy (No external ML object detection models)
- **Database**: DuckDB (Fast analytics, trade history, stats)
- **AI/LLM**: OpenAI GPT-5.5 (Structured JSON only)
- **Screen Capture**: mss, pywin32

## Directory Structure Overview
- `/desktop` - Electron architecture (main, preload, renderer, ipc, tray, overlay, updater).
- `/frontend` - Next.js UI for the dashboard.
- `/backend` - FastAPI routers, middleware, websocket, and services.
- `/ai` - AI reasoning and GPT integration.
- `/vision` - Computer Vision modules for screen capture, OCR, and OpenCV chart processing.
- `/core` - Core business logic engines (candle, ohlc, smc, market structure, etc.).
- `/models` - Pydantic models and TypeScript interfaces.
- `/shared` - Shared configurations and constants.
- `/database` - DuckDB schemas, DAOs, and queries.
- `/configs` - Environment and app configuration management.
- `/scripts` - Startup and utility scripts.
- `/tests` - Unit, Integration, and E2E tests.

## Setup Instructions
See `scripts/startup.bat` for quick start on Windows.
