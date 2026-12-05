"""
API del Catálogo de Documentos (servicio "api").

Entrega datos simulados del catálogo documental de la unidad administrativa.
Endpoints:
  GET /health                      -> estado del servicio (usado por el healthcheck)
  GET /api/documentos              -> lista completa (filtro opcional ?categoria=)
  GET /api/documentos/<id>         -> detalle de un documento
  GET /api/categorias              -> categorías con su cantidad de documentos

La configuración se recibe por variables de entorno (nunca escrita en el código).
"""
import json
import logging
import os
from collections import Counter
from pathlib import Path

from flask import Flask, jsonify, request

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = Path(os.getenv("DATA_FILE", BASE_DIR / "data" / "documentos.json"))


def cargar_documentos(ruta: Path) -> list[dict]:
    """Lee el catálogo simulado desde el archivo JSON."""
    with open(ruta, encoding="utf-8") as archivo:
        return json.load(archivo)


def configurar_logs(app: Flask) -> None:
    """Registra en consola (docker compose logs) y, si existe LOG_DIR, también en archivo."""
    formato = logging.Formatter("%(asctime)s %(levelname)s %(message)s")
    consola = logging.StreamHandler()
    consola.setFormatter(formato)
    app.logger.handlers = [consola]
    app.logger.setLevel(logging.INFO)

    log_dir = os.getenv("LOG_DIR")
    if log_dir and os.path.isdir(log_dir) and os.access(log_dir, os.W_OK):
        archivo = logging.FileHandler(os.path.join(log_dir, "api.log"), encoding="utf-8")
        archivo.setFormatter(formato)
        app.logger.addHandler(archivo)


def create_app() -> Flask:
    app = Flask(__name__)
    app.json.ensure_ascii = False  # respuestas con tildes legibles
    app.json.sort_keys = False

    # Valor sensible: se lee desde el entorno (.env), nunca se versiona.
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "")
    app.config["APP_VERSION"] = os.getenv("APP_VERSION", "1.0.0")
    app.config["APP_ENV"] = os.getenv("APP_ENV", "local")

    configurar_logs(app)
    documentos = cargar_documentos(DATA_FILE)

    if not app.config["SECRET_KEY"]:
        app.logger.warning("SECRET_KEY no definida: revise el archivo .env")

    @app.get("/health")
    def health():
        return jsonify(
            estado="ok",
            servicio="api-catalogo",
            version=app.config["APP_VERSION"],
            entorno=app.config["APP_ENV"],
            total_documentos=len(documentos),
        )

    @app.get("/api/documentos")
    def listar_documentos():
        categoria = (request.args.get("categoria") or "").strip()
        resultado = documentos
        if categoria:
            resultado = [d for d in documentos if d["categoria"].lower() == categoria.lower()]
        app.logger.info("Consulta catálogo categoria=%s resultados=%d", categoria or "todas", len(resultado))
        return jsonify(total=len(resultado), categoria=categoria or None, documentos=resultado)

    @app.get("/api/documentos/<int:doc_id>")
    def detalle_documento(doc_id: int):
        for documento in documentos:
            if documento["id"] == doc_id:
                return jsonify(documento)
        return jsonify(error="Documento no encontrado", id=doc_id), 404

    @app.get("/api/categorias")
    def listar_categorias():
        conteo = Counter(d["categoria"] for d in documentos)
        categorias = [{"nombre": nombre, "cantidad": cantidad} for nombre, cantidad in sorted(conteo.items())]
        return jsonify(total=len(categorias), categorias=categorias)

    @app.errorhandler(404)
    def no_encontrado(_error):
        return jsonify(error="Recurso no encontrado"), 404

    return app


app = create_app()

if __name__ == "__main__":
    # Solo para pruebas rápidas; en el contenedor se usa gunicorn.
    app.run(host="0.0.0.0", port=int(os.getenv("API_PORT", "5000")))
