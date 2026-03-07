# Imagen base ligera
FROM python:3.12-slim

# Usuario no root
RUN adduser --disabled-password --gecos "" appuser
WORKDIR /app

# Dependencias
COPY shared/ /app/shared/
COPY users/requirements.txt /app/users/requirements.txt
RUN pip install --no-cache-dir -r /app/users/requirements.txt

# Código
COPY users/src /app/users/src

# PYTHONPATH para importar shared
ENV PYTHONPATH=/app
WORKDIR /app/users

USER appuser
EXPOSE 8000

CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]
