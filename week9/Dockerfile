FROM node:24-alpine

LABEL org.opencontainers.image.source="https://github.com/lmlalalala/OSS_SW_Programming"

WORKDIR /app

COPY package.json package-lock.json ./

RUN npm ci

COPY index.js test.js ./

CMD ["npm", "test"]
