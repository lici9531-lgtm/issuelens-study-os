FROM python:3.11-slim

WORKDIR /app

# Optional poppler-utils for live PDF drag-and-drop extraction on cloud servers
RUN apt-get update && apt-get install -y --no-install-recommends poppler-utils && rm -rf /var/lib/apt/lists/* \
    && pip install --no-cache-dir Pillow \
    && useradd -m -u 1000 appuser

COPY server.py main.py cloud_store.py acp_bridge.py hot100_guides.py hot100_guides_p1.py hot100_guides_p2.py knowledge_content.py knowledge_deep_v3.py knowledge_feynman.py knowledge_textbook_v11.py knowledge_textbook_v12_takeaways_v11.py knowledge_textbook_v12_w1_w3.py knowledge_textbook_v12_w5.py knowledge_textbook_v12_w6_w8.py knowledge_textbook_v12_w9_w13.py knowledge_pillars.py knowledge_v4_unique.py knowledge_market_gaps.py v7_engine.py ./
COPY web ./web
COPY storage ./storage

RUN mkdir -p /app/storage/imported_docs /app/storage/pdf_extract /app/web/assets/imported \
    && chown -R appuser:appuser /app/storage /app/web/assets/imported

USER appuser

ENV PORT=8765
ENV PYTHONUNBUFFERED=1

EXPOSE 8765

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python3 -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8765/api/auth/status', timeout=3)" || exit 1

CMD ["python3", "server.py"]
