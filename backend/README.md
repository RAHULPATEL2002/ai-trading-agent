"""Trading API Backend - Quick Start Guide"""

# Production-Grade Trading Platform API

A high-performance, scalable FastAPI backend for an autonomous AI trading platform featuring ML-based signal generation, order management, position tracking, and risk management.

## Architecture Overview

### Technology Stack
- **Framework**: FastAPI 0.104.1 (async Python web framework)
- **Database**: PostgreSQL with SQLAlchemy ORM
- **Caching**: Redis
- **Message Queue**: Kafka (confluent-kafka)
- **Authentication**: JWT with python-jose
- **Validation**: Pydantic 2.5
- **Logging**: Python logging with rotation

### Directory Structure
```
backend/
├── app/
│   ├── api/              # API versioned routes
│   │   └── v1/
│   │       ├── endpoints/    # Route handlers
│   │       │   ├── health.py
│   │       │   ├── orders.py
│   │       │   ├── positions.py
│   │       │   └── signals.py
│   │       └── routes.py
│   ├── core/            # Core infrastructure
│   │   ├── config.py          # Settings management
│   │   ├── database.py        # SQLAlchemy setup
│   │   ├── db_dependencies.py # DB session dependency
│   │   ├── logging.py         # Structured logging
│   │   ├── exceptions.py      # Custom exceptions
│   │   └── dependencies.py    # DI container
│   ├── middleware/      # Request/response processing
│   │   ├── cors.py
│   │   ├── error_handler.py
│   │   └── request_logging.py
│   ├── models/          # Data models and schemas
│   │   ├── database.py        # SQLAlchemy ORM models
│   │   ├── schemas.py         # Base Pydantic schemas
│   │   └── trading.py         # Trading-specific schemas
│   ├── services/        # Business logic layer
│   │   ├── base.py            # Abstract service base class
│   │   ├── order.py           # Order management service
│   │   ├── position.py        # Position management service
│   │   └── signal.py          # Trading signal service
│   └── utils/           # Utility functions
│       └── logger.py
├── main.py              # Application entry point
├── requirements.txt     # Python dependencies
├── pyproject.toml       # Project configuration
├── .env.example         # Environment variables template
└── README.md            # This file
```

## Getting Started

### Prerequisites
- Python 3.11+
- PostgreSQL 14+
- Redis 7+ (for caching, optional for basic setup)
- Kafka 3.0+ (for event streaming, optional for basic setup)

### Installation

1. **Clone and navigate to backend**:
```bash
cd backend
```

2. **Create virtual environment**:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

4. **Configure environment**:
```bash
# Copy the example environment file
cp .env.example .env

# Edit .env with your configuration
nano .env  # or your preferred editor
```

### Required Environment Variables
```bash
# Application
APP_NAME=Trading Platform
APP_VERSION=0.1.0
ENVIRONMENT=development
DEBUG=true

# Database
DATABASE_URL=postgresql://user:password@localhost:5432/trading_db

# Server
SERVER_HOST=0.0.0.0
SERVER_PORT=8000

# CORS
CORS_ORIGINS=["http://localhost:3000", "http://localhost:8000"]
```

### Database Setup

1. **Create PostgreSQL database**:
```bash
createdb trading_db
```

2. **Run the application** (tables auto-create on startup):
```bash
python main.py
```

The application will automatically create all required tables on startup via the `init_db()` function.

## API Documentation

### Health Check Endpoints
```
GET /api/v1/health              # Overall health status
GET /api/v1/health/ready        # Kubernetes readiness probe
GET /api/v1/health/live         # Kubernetes liveness probe
GET /api/v1/info                # Application metadata
```

### Orders API
```
POST   /api/v1/orders                    # Create new order
GET    /api/v1/orders                    # List all orders
GET    /api/v1/orders/{order_id}         # Get order details
PATCH  /api/v1/orders/{order_id}         # Update order
DELETE /api/v1/orders/{order_id}         # Cancel order
GET    /api/v1/orders/by-symbol/{symbol} # Orders for symbol
POST   /api/v1/orders/{order_id}/fill    # Mark as filled
```

### Positions API
```
POST   /api/v1/positions                    # Open new position
GET    /api/v1/positions                    # List all positions
GET    /api/v1/positions/{position_id}      # Get position details
PATCH  /api/v1/positions/{position_id}      # Update position
DELETE /api/v1/positions/{position_id}      # Close position
GET    /api/v1/positions/symbol/{symbol}    # Position for symbol
POST   /api/v1/positions/{position_id}/price      # Update price/PnL
POST   /api/v1/positions/{position_id}/risk-levels # Set SL/TP
GET    /api/v1/positions/exposure/summary   # Portfolio exposure
```

### Trading Signals API
```
POST   /api/v1/signals                                    # Create signal
GET    /api/v1/signals                                    # List all signals
GET    /api/v1/signals/{signal_id}                        # Get signal details
DELETE /api/v1/signals/{signal_id}                        # Delete signal
GET    /api/v1/signals/by-symbol/{symbol}                 # Signals for symbol
GET    /api/v1/signals/by-type/{type}                     # Signals by type
GET    /api/v1/signals/unexecuted/pending                 # Unexecuted signals
GET    /api/v1/signals/recent/by-hours                    # Recent signals
GET    /api/v1/signals/confidence/high-confidence         # High confidence
POST   /api/v1/signals/{signal_id}/mark-executed          # Mark executed
GET    /api/v1/signals/stats/summary                      # Signal statistics
```

### Interactive API Documentation
Once running, access:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Core Features

### 1. Order Management
- Create, update, retrieve, and cancel orders
- Track order status (pending, filled, partially filled, cancelled)
- Record filled quantity and average fill price
- Link orders to trading signals

```python
from app.services.order import OrderService

order_service = OrderService(db)
order = order_service.create({
    "symbol": "BTC/USD",
    "order_type": "buy",
    "price": 45000.0,
    "quantity": 0.5
})
order_service.fill_order(order.id, 0.5, 44950.0)
```

### 2. Position Management
- Open long/short positions
- Calculate unrealized PnL
- Set stop loss and take profit levels
- Track portfolio exposure
- Adjust position quantities

```python
from app.services.position import PositionService

position_service = PositionService(db)
position = position_service.create({
    "symbol": "ETH/USD",
    "side": "long",
    "quantity": 10.0,
    "entry_price": 2500.0,
    "current_price": 2600.0
})
position_service.set_risk_levels(
    "ETH/USD",
    stop_loss_price=2400.0,
    take_profit_price=2800.0
)
exposure = position_service.get_total_exposure()
```

### 3. Trading Signal Management
- Store ML-generated trading signals
- Track signal confidence scores
- Link signals to executed orders
- Filter signals by type, confidence, and recency
- Generate signal statistics

```python
from app.services.signal import TradingSignalService

signal_service = TradingSignalService(db)
signal = signal_service.create({
    "symbol": "BTC/USD",
    "signal_type": "buy",
    "confidence": 0.85,
    "model_version": "v2.1.0",
    "reasoning": "Strong technical indicators"
})
high_confidence = signal_service.get_high_confidence_signals(min_confidence=0.75)
stats = signal_service.get_signal_statistics()
```

### 4. Risk Management
- Track portfolio-level risk metrics
- Calculate value at risk (VaR)
- Monitor margin levels and leverage
- Define maximum position sizes

### 5. Backtesting
- Store and retrieve backtest run results
- Track strategy performance metrics
- Compare multiple strategy iterations

## Running the Application

### Development
```bash
# With auto-reload
python main.py

# Or with uvicorn directly
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Production
```bash
# Using uvicorn with production settings
uvicorn main:app \
  --host 0.0.0.0 \
  --port 8000 \
  --workers 4 \
  --loop uvloop \
  --http httptools
```

### Docker
```bash
# Build
docker build -t trading-api:latest .

# Run
docker run -p 8000:8000 \
  -e DATABASE_URL=postgresql://user:pwd@db:5432/trading \
  trading-api:latest
```

## Configuration

### Environment Profiles

**Development** (`.env`):
```bash
ENVIRONMENT=development
DEBUG=true
CORS_ORIGINS=["http://localhost:3000", "http://localhost:8000"]
LOG_LEVEL=DEBUG
```

**Production** (`.env`):
```bash
ENVIRONMENT=production
DEBUG=false
CORS_ORIGINS=["https://api.yourdomain.com"]
LOG_LEVEL=INFO
```

### Settings Management

All configuration is handled via `app/core/config.py` using Pydantic BaseSettings:

```python
from app.core import Settings, get_settings

settings = get_settings()  # Loads from .env and environment variables
print(settings.DATABASE_URL)
print(settings.is_production())
```

## Logging

Structured logging with dual handlers:
- **Console**: Colored output in development
- **File**: Rotating file handler (`logs/trading_api.log`)

```python
from app.core import get_logger

logger = get_logger()
logger.info("Trade executed", extra={"order_id": order.id, "profit": 1000})
```

## Error Handling

Centralized exception handling with HTTP status code mapping:

```python
from app.core import AppException, ValidationException

try:
    # Validate order
    if price <= 0:
        raise ValidationException("Price must be positive")
except ValidationException as e:
    # Returns 422 Unprocessable Entity
    pass
```

## Database Models

### Core Models
- **User**: User accounts and authentication
- **Order**: Trading orders with status tracking
- **Position**: Open positions with PnL tracking
- **TradingSignal**: ML-generated signals
- **RiskMetrics**: Portfolio risk data
- **BacktestRun**: Backtesting results

All models include `created_at` and `updated_at` timestamps via `TimestampMixin`.

## Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/api/test_orders.py

# Run only unit tests
pytest -m unit
```

## Performance Optimization

### Database
- Connection pooling with `pool_recycle=3600`
- Indexed queries on frequently accessed fields
- Eager loading for related entities

### Caching
- Redis integration ready (placeholder in dependencies)
- HTTP caching headers for GET endpoints
- Computed field caching in services

### Async/Await
- All endpoints are async
- Non-blocking database operations
- Concurrent request handling

## Security

### Implemented
- CORS middleware with origin whitelist
- Request ID tracking for auditing
- Centralized error handling (no stack traces in production)
- Environment variable protection (secrets not in code)

### In Progress
- JWT authentication endpoints
- Role-based access control (RBAC)
- Input validation and sanitization
- Rate limiting

## Monitoring

### Health Checks
Three health check endpoints for different purposes:
- `/api/v1/health` - Overall system health
- `/api/v1/health/ready` - Kubernetes readiness probe
- `/api/v1/health/live` - Kubernetes liveness probe

### Metrics
- Request logging with latency tracking
- Error counting and reporting
- Database connection monitoring

### Logs
- Structured JSON logging in production
- Colored console logging in development
- Rotating file handler (10MB per file, 10 backups)

## Deployment

### Docker Compose
```yaml
version: '3.8'
services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      DATABASE_URL: postgresql://user:pwd@db:5432/trading
    depends_on:
      - db
      - redis
    volumes:
      - ./logs:/app/logs

  db:
    image: postgres:15
    environment:
      POSTGRES_DB: trading_db
      POSTGRES_PASSWORD: yourpassword
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:7
    ports:
      - "6379:6379"

volumes:
  postgres_data:
```

### Kubernetes
Ready for Kubernetes deployment with:
- Health check endpoints (readiness/liveness probes)
- Graceful shutdown handling
- Environment-based configuration
- Structured logging for aggregation

## Next Steps

1. **Implement Authentication**:
   - Create auth endpoints (`/api/v1/auth/login`, `/signup`)
   - Add JWT token validation middleware
   - Implement user role system

2. **ML Integration**:
   - Connect ML prediction service
   - Stream predictions to signals API
   - Implement backtesting framework

3. **Advanced Risk Management**:
   - Calculate Value at Risk (VaR)
   - Implement portfolio optimization
   - Add stress testing endpoints

4. **Testing**:
   - Add comprehensive pytest suite
   - Integration tests with test database
   - Load testing with locust

5. **DevOps**:
   - Add Dockerfile and docker-compose.yml
   - Set up CI/CD pipeline
   - Configure monitoring and alerting

## Troubleshooting

### Database Connection Error
```
sqlalchemy.exc.OperationalError: could not connect to server
```
**Solution**: Check `DATABASE_URL` in `.env` and ensure PostgreSQL is running.

### Port Already in Use
```
Address already in use: ('0.0.0.0', 8000)
```
**Solution**: Change port with `--port 8001` or kill existing process.

### Import Errors
```
ModuleNotFoundError: No module named 'app'
```
**Solution**: Run from project root directory and ensure virtual environment is activated.

## API Response Format

### Success Response
```json
{
  "data": { ... },
  "status": "success",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

### Error Response
```json
{
  "message": "Error description",
  "detail": "Additional details",
  "status_code": 400,
  "timestamp": "2024-01-15T10:30:00Z"
}
```

## Contributing

Guidelines for code contributions:
1. Follow PEP 8 style guide
2. Add type hints to all functions
3. Include docstrings on all public functions
4. Write unit tests for new features
5. Update this README with new features

## License

Proprietary - All rights reserved

## Support

For issues and questions:
1. Check this README and existing documentation
2. Review API docs at `/docs`
3. Check application logs in `logs/` directory
4. Open an issue in the project repository
