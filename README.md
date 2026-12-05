# s6-proyecto-devops

Tarea Unidad 2 
Catálogo de documentos para una unidad administrativa. Tiene un frontend con Nginx y una API en Python Flask, los dos corren en contenedores con Docker Compose. El repositorio tiene un pipeline en GitHub Actions que hace build, pruebas, valida el compose y un deploy simulado.

Repositorio: https://github.com/juako28/s6-proyecto-devops

## Cómo funciona

```
Navegador -> frontend (Nginx, puerto 8080) -> api (Flask, puerto 5000)
```

- **frontend**: muestra la página con los documentos y redirige las rutas `/api/...` al servicio `api`.
- **api**: entrega los datos del catálogo (son datos de prueba, están en `api/src/data/documentos.json`).
- Los dos servicios están en la misma red (`red_catalogo`). El frontend llama a la API como `http://api:5000`, no con localhost.
- Solo se publica el puerto 8080. La API no se puede abrir directo desde el equipo.

Endpoints de la API:

- `/health` -> estado del servicio
- `/api/documentos` -> lista de documentos
- `/api/documentos?categoria=Formularios` -> documentos de una categoría
- `/api/documentos/1` -> un documento
- `/api/categorias` -> categorías y cantidad de documentos

## Estructura

```
s6-proyecto-devops/
├── frontend/        Dockerfile y archivos de la página (src/)
├── api/             Dockerfile, código (src/) y pruebas (tests/)
├── config/nginx/    configuración de Nginx
├── .github/workflows/ci-pipeline.yml
├── docker-compose.yml
├── .env.example
├── .gitignore
└── evidencias/
```

## Requisitos

- Docker Desktop (con Docker Compose)
- Git
- Un navegador

Para revisar que Docker funciona:

```
docker --version
docker compose version
```

## Instalación

```
git clone https://github.com/juako28/s6-proyecto-devops.git
cd s6-proyecto-devops
```

Crear el archivo `.env` a partir del ejemplo:

```
copy .env.example .env
```

(en Linux o Git Bash es `cp .env.example .env`)

Después cambiar el valor de `SECRET_KEY` en el `.env`.

## Ejecución

Validar el archivo de compose:

```
docker compose config
```

Levantar los servicios:

```
docker compose up -d --build
```

Ver que estén funcionando (los dos tienen que decir `healthy`):

```
docker compose ps
```

Abrir en el navegador: http://localhost:8080

## Pruebas

Pruebas de la API con pytest (necesita Python 3.12):

```
cd api
pip install -r requirements-dev.txt
pytest -v
```

Probar que los servicios se comunican:

```
curl http://localhost:8080/api/health
curl http://localhost:8080/api/documentos
docker compose exec frontend wget -qO- http://api:5000/health
```

Y este tiene que fallar, porque la API no está publicada:

```
curl http://localhost:5000/health
```

## Logs

```
docker compose logs api
docker compose logs frontend
docker compose exec api cat /app/logs/api.log
```

## Detener

```
docker compose down
```

Si además se quiere borrar el volumen: `docker compose down -v`

## Pipeline (GitHub Actions)

El archivo está en `.github/workflows/ci-pipeline.yml` y se ejecuta con cada push o pull request a `main`. Tiene estos jobs:

1. **validar-config**: revisa el docker-compose.yml con `docker compose config`
2. **test**: corre las pruebas con pytest
3. **build**: construye las imágenes
4. **deploy-simulado**: levanta los contenedores en GitHub, prueba con curl, muestra los logs y los baja. No publica nada en servidores externos.
5. **escaneo-seguridad** (opcional): revisa las imágenes con Trivy, solo informa, no hace fallar el pipeline.

## Despliegue Blue-Green (prueba local)

Para probar una versión nueva sin bajar la que está funcionando, se puede levantar otra copia en el puerto 8081:

```
$env:APP_VERSION="1.1.0"; $env:FRONTEND_PORT="8081"
docker compose -p catalogo-green up -d --build
curl http://localhost:8081/api/health
```

Si la versión nueva falla se baja con `docker compose -p catalogo-green down -v` y la del 8080 sigue funcionando.

## Seguridad

- El archivo `.env` no se sube al repositorio, está en el `.gitignore`. Solo se sube `.env.example` con valores de ejemplo.
- La API no está expuesta, solo el frontend usa un puerto del equipo.
- La API corre con un usuario sin permisos de root y con el sistema de archivos en solo lectura.
- Las imágenes usan versiones fijas (`nginx:1.30-alpine` y `python:3.12-slim`) en vez de `latest`.

## Problemas comunes

- **"env file .env not found"**: falta crear el `.env` desde el `.env.example`.
- **El puerto 8080 está ocupado**: cambiar `FRONTEND_PORT` en el `.env`.
- **La página dice "sin conexión con la API"**: revisar `docker compose ps` y `docker compose logs api`.
