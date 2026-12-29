FROM python:3.13-slim
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN useradd --no-create-home appuser 
USER appuser 
EXPOSE 8000
CMD ["gunicorn","config.wsgi","--bind","0.0.0.0:8000","--workers","2","--threads","4"]
