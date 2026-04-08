FROM python:3.12-slim-bookworm

WORKDIR /app

COPY requirement.txt .
ENV PIP_DEFAULT_TIMEOUT=1000
RUN pip install --no-cache-dir --retries 10 --timeout 1000 -r requirement.txt

COPY . .

# Production-Grade environment variables
ENV API_BASE_URL=https://api-inference.huggingface.co/v1/
ENV MODEL_NAME=meta-llama/Llama-3-70b-instruct

EXPOSE 8013
CMD ["python", "-m", "server.app"]
