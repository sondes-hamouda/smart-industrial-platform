# Utilise l'image officielle légère de NGINX
FROM nginx:alpine

# Copie de la configuration NGINX personnalisée
COPY default.conf /etc/nginx/conf.d/default.conf
COPY security_headers.conf /etc/nginx/conf.d/security_headers.conf

# Vérification permissions (optionnel mais propre)
RUN chmod 644 /etc/nginx/conf.d/*.conf

# Exposition du port 80
EXPOSE 80

# Lancer NGINX en mode non-démon (standard dans Docker)
CMD ["nginx", "-g", "daemon off;"]

