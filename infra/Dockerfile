FROM python:3.10-slim

WORKDIR /app
COPY . /app

RUN pip install --no-cache-dir -r requirements.txt

ENV FLASK_ENV=development
EXPOSE 8080

CMD ["python", "-m", "app.main"]
