# 1) Construction : Node compile React/TypeScript en fichiers statiques (HTML, JS, CSS)
FROM node:22-alpine AS build
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
# Adresse de l'API vue PAR LE NAVIGATEUR (inscrite dans le JavaScript au moment du build)
ARG VITE_API_URL=http://localhost:9000
ENV VITE_API_URL=$VITE_API_URL
RUN npm run build

# 2) Service : Nginx sert les fichiers construits (Node n'est plus nécessaire)
FROM nginx:1.27-alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80