# Imagen del servicio "frontend" (Nginx sobre Alpine)
# Versión específica de la rama estable de Nginx, en lugar de "latest".
FROM nginx:1.30-alpine

# Archivos estáticos de la interfaz (catálogo, categorías y estado del servicio).
COPY src/ /usr/share/nginx/html/

# La configuración del proxy (config/nginx/default.conf) se monta desde Compose
# en modo solo lectura, para poder ajustarla sin reconstruir la imagen.

EXPOSE 80
