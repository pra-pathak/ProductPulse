FROM node:24.15.0-bookworm-slim AS web
WORKDIR /opt/pulse/apps/web
ENV NEXT_TELEMETRY_DISABLED=1
COPY apps/web/package*.json ./
RUN npm ci --no-audit --no-fund
COPY apps/web/ ./
COPY data/synthetic/quick_commerce_v1.csv /opt/pulse/data/synthetic/
RUN npm run build

FROM python:3.12.14-slim-bookworm
ENV NEXT_TELEMETRY_DISABLED=1 UV_PYTHON_DOWNLOADS=never PYTHONDONTWRITEBYTECODE=1
WORKDIR /opt/pulse
RUN pip install --no-cache-dir uv==0.12.18
COPY pyproject.toml uv.lock .python-version ./
COPY ml/ ml/
RUN uv sync --locked --no-dev --no-cache
COPY services/ services/
COPY data/ data/
COPY infra/ infra/
COPY --from=web /usr/local/bin/node /usr/local/bin/node
COPY --from=web /opt/pulse/apps/web apps/web
ENV PATH="/opt/pulse/.venv/bin:$PATH"
USER 65534:65534
CMD ["python","infra/dev.py","--release"]
