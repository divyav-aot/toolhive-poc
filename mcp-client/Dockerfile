FROM python:3.11-slim

WORKDIR /app

# Copy requirements and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy client code
COPY client.py chatbot.py wait-and-run.py .

# Make scripts executable
RUN chmod +x client.py chatbot.py wait-and-run.py

# Run tests by default (keeps container running)
# For interactive chatbot, exec into pod and run: python wait-and-run.py
CMD ["/bin/sh", "-c", "python client.py; echo 'Tests completed. Container will keep running.'; sleep infinity"]

