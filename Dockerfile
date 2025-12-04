FROM ubuntu:latest
LABEL authors="admin"

FROM python:3.12-slim

WORKDIR /app
COPY . /app

RUN pip install --no-cache-dir -r requirements.txt

# Вказуємо команду запуску скрипта
CMD ["python", "main.py"]
