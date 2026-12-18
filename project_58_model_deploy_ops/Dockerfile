FROM python:3.11-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r requirements.txt && useradd --create-home --uid 10001 appuser
COPY project_58_model_deploy_ops /app/project_58_model_deploy_ops
USER 10001:10001
EXPOSE 8058
CMD ["uvicorn","project_58_model_deploy_ops.api:app","--host","0.0.0.0","--port","8058"]
