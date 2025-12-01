FROM python:3.11-slim

WORKDIR /app

# Copy requirements and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy server code
COPY server.py .

# Make server executable
RUN chmod +x server.py

# Expose the port (for HTTP transport, though we're using stdio)
EXPOSE 8080

# Run the server
CMD ["python", "server.py"]

