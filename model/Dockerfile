FROM python:3.12-slim

WORKDIR /srv
COPY model/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY model/app ./app
COPY model/tests ./tests

ENV REGISTRY_DIR=/srv/registry
CMD ["python", "-m", "app.train"]
