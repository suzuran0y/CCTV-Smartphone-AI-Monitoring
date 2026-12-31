FROM python:3.12-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 HOME=/tmp
WORKDIR /opt/sentinel
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends tzdata libgomp1 \
    && rm -rf /var/lib/apt/lists/*
COPY deploy/requirements.txt ./requirements.txt
RUN python -m pip install --no-cache-dir -r requirements.txt \
    && python -c "import cv2, volcenginesdkarkruntime; cv2.QRCodeEncoder_create()"

COPY server.py version.properties LICENSE deploy/admin.py ./
COPY app/ ./app/
USER 1000:1000
EXPOSE 8000
ENTRYPOINT ["python", "server.py", "--container", "--data-dir", "/data"]
