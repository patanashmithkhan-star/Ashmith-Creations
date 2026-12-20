FROM node:24-bookworm-slim AS assets
WORKDIR /source
COPY package.json package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY frontend/ frontend/
COPY app/static/providers.js app/static/providers.js
RUN npm run build

FROM python:3.12-slim
WORKDIR /srv/portfolio
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 DATA_DIR=/var/lib/portfolio
COPY requirements.lock requirements-production.lock ./
RUN python -m pip install --no-cache-dir -r requirements-production.lock && \
    groupadd -g 10001 portfolio && useradd -u 10001 -g portfolio --no-create-home portfolio && \
    install -d -o portfolio -g portfolio -m 0700 /var/lib/portfolio
COPY app/ app/
COPY --from=assets /source/app/static/build/ app/static/build/
COPY portfolio/ portfolio/
COPY ops/ ops/
COPY docs/openapi.json docs/openapi.json
COPY manage.py ./
USER portfolio
EXPOSE 8000
CMD ["sh", "-c", "exec python -m uvicorn app.asgi:app --host 0.0.0.0 --port ${PORT:-8000} --no-access-log --no-proxy-headers"]
