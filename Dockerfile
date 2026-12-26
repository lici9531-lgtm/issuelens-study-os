FROM python:3.11-slim

WORKDIR /app

# Optional poppler-utils for live PDF drag-and-drop extraction on cloud servers
RUN apt-get update && apt-get install -y --no-install-recommends poppler-utils && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir Pillow

COPY server.py knowledge_content.py knowledge_deep_v3.py knowledge_pillars.py knowledge_v4_unique.py knowledge_market_gaps.py v7_engine.py ./
COPY web ./web
COPY storage ./storage

ENV PORT=8765
ENV PYTHONUNBUFFERED=1

EXPOSE 8765

CMD ["python3", "server.py"]
