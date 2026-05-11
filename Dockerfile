# "Building" the venv
FROM dhi.io/python:3.14-alpine3.23-dev AS build-stage

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PATH="/app/venv/bin:$PATH"

WORKDIR /app

COPY requirements.txt /app

RUN python -m venv /app/venv

RUN pip install --no-cache-dir --upgrade pip && pip install --no-cache-dir -r requirements.txt

# Runtime stage
FROM dhi.io/python:3.14-alpine3.23 AS runtime-stage

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PATH="/app/venv/bin:$PATH"

WORKDIR /app

COPY --from=build-stage /app/venv /app/venv

COPY main.py .

CMD ["python", "/app/main.py"]
