FROM python:3.12-slim

WORKDIR /srv
COPY common /tmp/common
COPY dashboard/requirements.txt .
RUN pip install --no-cache-dir /tmp/common -r requirements.txt
COPY dashboard/app.py .

EXPOSE 8501
CMD ["streamlit", "run", "app.py", "--server.address=0.0.0.0", "--server.port=8501", "--browser.gatherUsageStats=false"]
