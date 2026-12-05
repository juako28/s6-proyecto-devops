# Imagen del servicio "api" (Python Flask)
# Versión específica de la imagen base (no "latest") para builds reproducibles.
FROM python:3.12-slim

# Evita archivos .pyc (el contenedor corre con sistema de archivos de solo lectura)
# y muestra los logs al instante en "docker compose logs".
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Primero las dependencias: aprovecha la caché de capas si solo cambia el código.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Código y datos simulados del catálogo.
COPY src/ .

# Usuario sin privilegios (mínimo privilegio) y carpeta de registros para el volumen.
RUN useradd --system --uid 10001 --no-create-home appuser \
    && mkdir -p /app/logs \
    && chown appuser /app/logs
USER appuser

# Puerto interno: no se publica al anfitrión, solo se usa dentro de la red de Compose.
EXPOSE 5000

# Servidor WSGI de producción en lugar del servidor de desarrollo de Flask.
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", \
     "--worker-tmp-dir", "/dev/shm", "--access-logfile", "-", "app:app"]
