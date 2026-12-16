# Build in de root van de repository met -f platform/Dockerfile
FROM python:3.12-slim
WORKDIR /srv/nmu/platform
ENV PYTHONDONTWRITEBYTECODE=1 NMU_DATA=/data
COPY platform/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt "psycopg[binary]>=3.2,<4" tzdata && useradd --system --uid 10001 pilot && mkdir /data && chown pilot /data
COPY assets/ /srv/nmu/assets/
COPY index.html /srv/nmu/index.html
COPY platform/core.py platform/server.py platform/market.py platform/schema.sql platform/app.html platform/app.css platform/app.js platform/backup.py platform/register_check.py platform/features.py platform/vault.py platform/delivery.py ./
USER pilot
VOLUME ["/data"]
EXPOSE 8123
CMD ["uvicorn","server:app","--host","0.0.0.0","--port","8123","--no-access-log","--no-proxy-headers"]
