# Dockerfile
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

WORKDIR /app

# system deps (small)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential gcc libpq-dev curl git \
    && rm -rf /var/lib/apt/lists/*

# copy dependency list first to leverage docker cache
COPY requirements.txt /app/requirements.txt
RUN pip install --upgrade pip
RUN pip install -r /app/requirements.txt

# copy project
COPY . /app

# create a non-root user for runtime (optional for dev; adjust for prod)
RUN useradd -m jetflow || true
RUN pip install python-socketio[asyncio_server] daphne gunicorn
USER jetflow

ENV PATH="/home/jetflow/.local/bin:${PATH}"

EXPOSE 8000

# default command - use gunicorn for production; for dev we'll use manage.py runserver
CMD ["daphne", "-b", "0.0.0.0", "-p", "8000", "-v", "2", "jetflow.asgi:application"]