"""
Pruebas automatizadas de la API del catálogo.
Se ejecutan localmente con `pytest -v` (desde la carpeta api/) y en GitHub Actions (job "test").
"""
import pytest

from app import create_app


@pytest.fixture()
def cliente():
    app = create_app()
    app.config["TESTING"] = True
    return app.test_client()


def test_health_responde_ok(cliente):
    """El endpoint /health debe responder 200 y estado 'ok' (lo usa el healthcheck)."""
    respuesta = cliente.get("/health")
    assert respuesta.status_code == 200
    datos = respuesta.get_json()
    assert datos["estado"] == "ok"
    assert datos["servicio"] == "api-catalogo"
    assert datos["total_documentos"] > 0


def test_documentos_entrega_catalogo(cliente):
    """El endpoint contextual /api/documentos debe entregar el catálogo simulado."""
    respuesta = cliente.get("/api/documentos")
    assert respuesta.status_code == 200
    datos = respuesta.get_json()
    assert datos["total"] == 10
    assert len(datos["documentos"]) == datos["total"]


def test_documentos_tienen_campos_requeridos(cliente):
    """Cada documento debe incluir los campos que muestra el frontend."""
    campos = {"id", "codigo", "titulo", "categoria", "area_responsable", "version", "fecha_actualizacion", "estado"}
    documentos = cliente.get("/api/documentos").get_json()["documentos"]
    for documento in documentos:
        assert campos.issubset(documento.keys())


def test_filtro_por_categoria(cliente):
    """El filtro ?categoria= debe devolver solo documentos de esa categoría (sin distinguir mayúsculas)."""
    datos = cliente.get("/api/documentos?categoria=procedimientos").get_json()
    assert datos["total"] == 3
    assert all(d["categoria"] == "Procedimientos" for d in datos["documentos"])


def test_categoria_inexistente_devuelve_lista_vacia(cliente):
    datos = cliente.get("/api/documentos?categoria=NoExiste").get_json()
    assert datos["total"] == 0


def test_detalle_documento(cliente):
    respuesta = cliente.get("/api/documentos/8")
    assert respuesta.status_code == 200
    assert respuesta.get_json()["codigo"] == "INS-201"


def test_documento_inexistente_devuelve_404(cliente):
    respuesta = cliente.get("/api/documentos/999")
    assert respuesta.status_code == 404


def test_categorias(cliente):
    datos = cliente.get("/api/categorias").get_json()
    nombres = [c["nombre"] for c in datos["categorias"]]
    assert "Normativa" in nombres
    assert sum(c["cantidad"] for c in datos["categorias"]) == 10
