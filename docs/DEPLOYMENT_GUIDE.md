
# Deployment Guide

## Quick Start (Local Development)

### 1. Prerequisites

- Python 3.9 or higher

- pip (Python package manager)

- (Optional) PostgreSQL for production database

- (Optional) Redis for caching

### 2. Installation

```bash

# Clone or navigate to the project directory

cd tradingbot

# Create virtual environment

python -m venv venv

# Activate virtual environment

# On Windows:

venv\Scripts\activate

# On Mac/Linux:

source venv/bin/activate

# Install dependencies

pip install -r requirements.txt

```text

### 3. Configuration

```bash

# Copy example config

cp config.example.env .env

# Edit .env with your settings

# Required: Add your exchange API keys

# Optional: Add notification credentials

notepad .env  # Windows
nano .env     # Mac/Linux

```text

### 4. Initialize Database

```bash

python scripts/init_db.py

```text

### 5. Start the Bot

**Option A: Command Line Bot**

```bash

python scripts/start_bot.py

```text

**Option B: API + Dashboard**

Terminal 1 (Backend API):

```bash

python main.py

```text

Terminal 2 (Dashboard):

```bash

streamlit run dashboard/app.py

```text

Access dashboard at: http://localhost:8501

## Production Deployment

### Option 1: Docker (Recommended)

Create `Dockerfile`:

```dockerfile

FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "main.py"]

```text

Create `docker-compose.yml`:

```yaml

version: '3.8'

services:
  bot-api:
    build: .
    ports:

      - "8000:8000"
    environment:

      - DATABASE_URL=postgresql://user:pass@db:5432/tradingbot

      - REDIS_URL=redis://redis:6379/0
    depends_on:

      - db

      - redis
    volumes:

      - .env:/app/.env

  dashboard:
    build: .
    command: streamlit run dashboard/app.py
    ports:

      - "8501:8501"
    depends_on:

      - bot-api

  db:
    image: postgres:14
    environment:
      POSTGRES_DB: tradingbot
      POSTGRES_USER: user
      POSTGRES_PASSWORD: password
    volumes:

      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:7-alpine
    ports:

      - "6379:6379"

volumes:
  postgres_data:

```text

Deploy:

```bash

docker-compose up -d

```text

### Option 2: Cloud Platform (Replit)

1. Go to [Replit](https://replit.com)

2. Create new Repl → Import from GitHub

3. Add secrets in Replit's Secrets tab:

   - `BINANCE_API_KEY`

   - `BINANCE_API_SECRET`

   - etc.

4. Click "Run"

### Option 3: VPS (Digital Ocean, AWS, etc.)

```bash

# SSH into your VPS

ssh user@your-server-ip

# Clone repository

git clone <your-repo-url>
cd tradingbot

# Install dependencies

pip3 install -r requirements.txt

# Configure environment

nano .env

# Install screen for background running

sudo apt-get install screen

# Start in screen session

screen -S tradingbot
python scripts/start_bot.py

# Detach: Ctrl+A, then D

# Reattach: screen -r tradingbot

```text

### Option 4: Cloud Run (Google Cloud)

```bash

# Build container

gcloud builds submit --tag gcr.io/PROJECT-ID/trading-bot

# Deploy

gcloud run deploy trading-bot \
  --image gcr.io/PROJECT-ID/trading-bot \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated

```text

## Environment Variables

### Required

- `BINANCE_API_KEY` - Your Binance API key

- `BINANCE_API_SECRET` - Your Binance API secret

### Optional but Recommended

- `DATABASE_URL` - PostgreSQL connection string

- `REDIS_URL` - Redis connection string

- `TELEGRAM_BOT_TOKEN` - For notifications

- `TELEGRAM_CHAT_ID` - Your Telegram chat ID

### Security

- `ENCRYPTION_KEY` - For encrypting API keys (change default!)

- `JWT_SECRET_KEY` - For API authentication (change default!)

## Post-Deployment Checklist

- [ ] API keys configured and tested

- [ ] Database initialized

- [ ] Start with PAPER TRADING mode

- [ ] Test notifications

- [ ] Run backtest on strategies

- [ ] Monitor for 1-2 weeks in paper mode

- [ ] Set up monitoring/alerts

- [ ] Enable live trading (if ready)

## Monitoring

### Logs

```bash

# View logs (if using screen)

screen -r tradingbot

# View logs (if using Docker)

docker-compose logs -f bot-api

```text

### Health Checks

```bash

# Check API status

curl http://localhost:8000/

# Check trading status

curl http://localhost:8000/api/v1/status

```text

### Performance Monitoring

Set up Sentry for error tracking:

```bash

# Add to .env

SENTRY_DSN=your-sentry-dsn

```text

## Backup

### Database Backup

```bash

# PostgreSQL backup

pg_dump tradingbot > backup_$(date +%Y%m%d).sql

# Restore

psql tradingbot < backup_20240101.sql

```text

### Configuration Backup

```bash

# Backup .env file securely

cp .env .env.backup

# Store in secure location (NOT in git!)

```text

## Updating

```bash

# Pull latest changes

git pull origin main

# Update dependencies

pip install -r requirements.txt --upgrade

# Restart bot

# ... restart process depending on deployment method

```text

## Troubleshooting

### Bot won't start

- Check `.env` file exists and has correct values

- Verify API keys are valid

- Check database connection

### No trades executing

- Verify strategies are enabled

- Check risk management limits

- Review logs for signals

### Exchange API errors

- Check API key permissions (read + trade)

- Verify IP whitelist if enabled

- Check rate limits

## Security Best Practices

1. **API Keys**

   - Use exchange API keys with IP whitelist

   - Enable only necessary permissions (trade, read)

   - Never commit API keys to git

2. **Server**

   - Use HTTPS in production

   - Enable firewall

   - Keep system updated

   - Use strong passwords

3. **Database**

   - Use strong database password

   - Restrict database access

   - Regular backups

4. **Monitoring**

   - Set up alerts for unusual activity

   - Monitor trade execution

   - Review logs regularly

## Support

Need help? Contact:

- Email: support@cryptoai-bot.com

- Discord: [Community Server]

- GitHub Issues: [Repository Issues]

