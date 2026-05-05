FROM python:3.13-slim

WORKDIR /app

# Build context = repo root (set in docker-compose)
COPY api/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
RUN playwright install chromium --with-deps

# Copy api source
COPY api/ .

# Copy root scripts so scrapers can import them
COPY reddit_research.py yahoo_auction_research.py \
     amazon_japan_research.py mercari_japan_research.py \
     yt_research.py /root-scripts/

ENV PYTHONPATH=/root-scripts

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
