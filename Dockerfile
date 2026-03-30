FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

COPY pyproject.toml README.md ./
COPY bridge ./bridge

RUN pip install --no-cache-dir .

CMD ["python", "-m", "bridge.main"]
