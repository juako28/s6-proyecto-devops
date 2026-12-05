// El frontend llama a la API con rutas /api/...
// Nginx reenvía esas rutas al servicio "api" dentro de la red de Docker Compose.

function cargarEstado() {
  fetch("/api/health")
    .then(function (resp) { return resp.json(); })
    .then(function (datos) {
      document.getElementById("estado").textContent =
        datos.estado + " (version " + datos.version + ", entorno " + datos.entorno + ")";
    })
    .catch(function () {
      document.getElementById("estado").textContent = "sin conexión con la API";
    });
}

function cargarCategorias() {
  fetch("/api/categorias")
    .then(function (resp) { return resp.json(); })
    .then(function (datos) {
      var select = document.getElementById("categoria");
      datos.categorias.forEach(function (c) {
        var opcion = document.createElement("option");
        opcion.value = c.nombre;
        opcion.textContent = c.nombre + " (" + c.cantidad + ")";
        select.appendChild(opcion);
      });
    });
}

function cargarDocumentos() {
  var categoria = document.getElementById("categoria").value;
  var url = "/api/documentos";
  if (categoria !== "") {
    url = url + "?categoria=" + encodeURIComponent(categoria);
  }

  fetch(url)
    .then(function (resp) { return resp.json(); })
    .then(function (datos) {
      var tabla = document.getElementById("documentos");
      tabla.innerHTML = "";
      datos.documentos.forEach(function (doc) {
        var fila = document.createElement("tr");
        [doc.codigo, doc.titulo, doc.categoria, doc.area_responsable,
         doc.version, doc.fecha_actualizacion, doc.estado].forEach(function (valor) {
          var celda = document.createElement("td");
          celda.textContent = valor;
          fila.appendChild(celda);
        });
        tabla.appendChild(fila);
      });
      document.getElementById("total").textContent = datos.total + " documento(s)";
      document.getElementById("error").textContent = "";
    })
    .catch(function () {
      document.getElementById("error").textContent =
        "No se pudo obtener el catálogo desde la API.";
    });
}

document.getElementById("categoria").addEventListener("change", cargarDocumentos);

cargarEstado();
cargarCategorias();
cargarDocumentos();
