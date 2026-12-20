FROM python:3.13-slim

WORKDIR /app
RUN pip install --no-cache-dir Markdown==3.11.4
COPY sync-content.py .

CMD ["python", "sync-content.py"]
