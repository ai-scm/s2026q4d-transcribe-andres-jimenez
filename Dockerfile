FROM python:3.11-slim-bookworm

# Instalar uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# Configuración del entorno
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV UV_COMPILE_BYTECODE=1
ENV UV_LINK_MODE=copy
ENV PATH="/app/.venv/bin:$PATH"

WORKDIR /app

# Instalar FFmpeg y FFprobe
RUN apt-get update
RUN apt-get install -y --no-install-recommends ffmpeg ca-certificates
RUN apt-get clean
RUN rm -rf /var/lib/apt/lists/*

# Copiar configuración, documentación y código
COPY pyproject.toml uv.lock README.md ./
COPY src ./src

# Instalar dependencias y el proyecto
RUN uv sync --frozen --no-dev

# Mantener el contenedor activo
CMD ["sleep", "infinity"]