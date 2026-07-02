FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY attack_chain.py .
CMD ["python", "attack_chain.py"]
