# Cats vs Dogs - Node.js application image
FROM node:20-alpine

WORKDIR /usr/src/app

# install only production dependencies (layer is cached if package files do not change)
COPY package*.json ./
RUN npm ci --omit=dev

# copy the application source
COPY src ./src

# version label baked into the image (shown on the web page)
ARG APP_VERSION=v1
ENV PORT=3000 \
    NODE_ENV=production \
    APP_VERSION=${APP_VERSION}
EXPOSE 3000

# run as the non-root "node" user that ships with the image
USER node

HEALTHCHECK --interval=30s --timeout=3s CMD wget -qO- http://localhost:3000/health || exit 1

CMD ["node", "src/server.js"]
