FROM python:3.12-slim-bookworm

WORKDIR /app

COPY requirement.txt .
RUN pip install --no-cache-dir -r requirement.txt

COPY . .

# Production-Grade environment variables
ENV API_BASE_URL=https://api-inference.huggingface.co/v1/
ENV MODEL_NAME=meta-llama/Llama-3-70b-instruct

EXPOSE 8012
CMD ["python", "-m", "server.app"]
