FROM python:3.11-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt     && useradd --create-home --uid 10001 appuser
COPY . .
RUN mkdir -p /data && chown -R appuser:appuser /app /data
USER appuser
ENV PROJECT51_SYNC_DATABASE_PATH=/data/project51-sync.sqlite3
EXPOSE 8051
HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8051/health', timeout=3)"
CMD ["uvicorn", "project_51_end_to_end_workflow.pipeline:app", "--host", "0.0.0.0", "--port", "8051"]
