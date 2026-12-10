FROM python:3.12-slim

WORKDIR /srv
COPY common /tmp/common
COPY pipeline/requirements.txt .
RUN pip install --no-cache-dir /tmp/common -r requirements.txt
COPY pipeline/etl ./etl
COPY pipeline/tests ./tests

CMD ["python", "-m", "etl.run"]
