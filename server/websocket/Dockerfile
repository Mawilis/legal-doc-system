# VERSION: v1.1.0-NODE24-LOCKED-PRODUCTION
# CHANGELOG: Use the Node 24 runtime and npm's production-only lockfile install.
FROM node:24-alpine

WORKDIR /app

# Install dependencies
COPY package*.json ./
RUN npm ci --omit=dev --legacy-peer-deps

# Copy source
COPY . .

# Expose WebSocket port
EXPOSE 3001

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
  CMD node -e "require('http').get('http://localhost:3001/health', (r) => {process.exit(r.statusCode === 200 ? 0 : 1)})"

# Start server
CMD ["node", "index.js"]
