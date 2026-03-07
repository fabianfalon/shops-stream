FROM python:3.12-slim

RUN adduser --disabled-password --gecos "" appuser
WORKDIR /app

COPY shared/ /app/shared/
COPY orders/requirements.txt /app/orders/requirements.txt
RUN pip install --no-cache-dir -r /app/orders/requirements.txt

COPY orders/src /app/orders/src

ENV PYTHONPATH=/app
WORKDIR /app/orders

USER appuser
EXPOSE 8000

CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]
