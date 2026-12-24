FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1
WORKDIR /app
RUN pip install --no-cache-dir pg8000==1.31.8
COPY main.py .
CMD ["python", "main.py"]
