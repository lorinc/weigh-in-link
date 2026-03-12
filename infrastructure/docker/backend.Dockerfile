# Stage 1: Build
FROM node:18-alpine AS builder

WORKDIR /app

COPY src/backend/package*.json ./

RUN npm ci --only=production

COPY src/backend/ ./

# Stage 2: Production
FROM gcr.io/distroless/nodejs18-debian11

WORKDIR /app

COPY --from=builder /app/node_modules ./node_modules
COPY --from=builder /app ./

USER nonroot:nonroot

EXPOSE 8080

CMD ["index.js"]
