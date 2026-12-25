FROM python:3.12-slim

EXPOSE 5000

WORKDIR /app

COPY requirements.txt .

RUN python -m pip install --no-cache-dir -r requirements.txt

COPY wsgi.py .
COPY config.py .
COPY application application

USER 10001:10001
CMD [ "python", "wsgi.py" ]
