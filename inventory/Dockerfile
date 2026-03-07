FROM python:3.12-slim

RUN adduser --disabled-password --gecos "" appuser
WORKDIR /app

COPY shared/ /app/shared/
COPY inventory/requirements.txt /app/inventory/requirements.txt
RUN pip install --no-cache-dir -r /app/inventory/requirements.txt

COPY inventory/src /app/inventory/src

ENV PYTHONPATH=/app
WORKDIR /app/inventory

USER appuser
EXPOSE 8000

CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]
