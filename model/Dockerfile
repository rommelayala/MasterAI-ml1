FROM python:3.12-slim

WORKDIR /srv
COPY common /tmp/common
COPY model/requirements.txt .
RUN pip install --no-cache-dir /tmp/common -r requirements.txt
COPY model/app ./app
COPY model/tests ./tests

ENV REGISTRY_DIR=/srv/registry
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
