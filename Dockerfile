FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY energy_storage energy_storage
RUN useradd -m appuser
USER appuser
EXPOSE 8000
CMD ["uvicorn","energy_storage.api:app","--host","0.0.0.0","--port","8000"]
