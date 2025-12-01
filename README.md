# ToolHive MCP Server and Client POC

This project demonstrates how to deploy a simple MCP (Model Context Protocol) server and client to Kubernetes using ToolHive CRDs.

## Project Structure

```
.
├── mcp-server/          # MCP server implementation
│   ├── server.py       # FastAPI-based MCP server
│   ├── requirements.txt # Python dependencies
│   └── Dockerfile      # Container image definition
├── mcp-client/          # MCP client implementation
│   ├── chatbot.py      # Interactive chatbot client (default)
│   ├── client.py       # Automated test suite client
│   ├── requirements.txt # Python dependencies
│   └── Dockerfile      # Container image definition
├── k8s/                 # Kubernetes manifests
│   ├── mcpserver.yaml  # ToolHive MCPServer CRD
│   └── mcpclient-deployment.yaml # Client deployment
└── DEPLOYMENT.md        # Detailed deployment guide
```

## Features

### MCP Server
- **Tools**: echo, add, get_time
- **Resources**: server://info, server://status
- **Transport**: HTTP (streamable-http compatible)
- **Protocol**: MCP JSON-RPC over HTTP

### MCP Client
- **Chatbot** (default): Interactive conversational interface
  - Natural language commands
  - Supports all server tools and resources
  - User-friendly help system
- **Test Suite**: Automated test client
  - Tests all server tools and resources
  - Validates MCP protocol implementation
- Connects via Kubernetes service DNS

## Quick Start

1. **Authenticate with container registry** (choose one):
   
   **GitHub Container Registry (Recommended - Free):**
   ```powershell
   # Get token from https://github.com/settings/tokens (needs write:packages scope)
   $GITHUB_USERNAME = "YOUR_GITHUB_USERNAME"
   $GITHUB_TOKEN = "YOUR_GITHUB_TOKEN"
   echo $GITHUB_TOKEN | docker login ghcr.io -u $GITHUB_USERNAME --password-stdin
   ```
   
   **Docker Hub:**
   ```powershell
   docker login  # Requires Docker Hub account
   ```

2. **Build and push images**:
   
   On Windows PowerShell (GitHub Container Registry):
   ```powershell
   # Replace 'yourusername' with your GitHub username
   $env:REGISTRY="ghcr.io/yourusername"
   .\build.ps1
   docker push ghcr.io/yourusername/simple-mcp-server:latest
   docker push ghcr.io/yourusername/mcp-client:latest
   ```
   
   On Windows PowerShell (Docker Hub):
   ```powershell
   # Replace 'yourusername' with your Docker Hub username
   $env:REGISTRY="docker.io/yourusername"
   .\build.ps1
   docker push docker.io/yourusername/simple-mcp-server:latest
   docker push docker.io/yourusername/mcp-client:latest
   ```
   
   **Registry Examples:**
   - GitHub: `ghcr.io/yourusername` (replace `yourusername` with your GitHub username) - **Recommended if you don't have Docker Hub**
   - Docker Hub: `docker.io/yourusername` (replace `yourusername` with your Docker Hub username)

3. **Update image references** in `k8s/mcpserver.yaml` and `k8s/mcpclient-deployment.yaml`:
   - Replace `your-registry/simple-mcp-server:latest` with your actual image (e.g., `docker.io/yourusername/simple-mcp-server:latest`)
   - Replace `your-registry/mcp-client:latest` with your actual image (e.g., `docker.io/yourusername/mcp-client:latest`)

4. **Deploy to Kubernetes**:
   ```bash
   kubectl apply -f k8s/mcpserver.yaml
   kubectl apply -f k8s/mcpclient-deployment.yaml
   ```

5. **Interact with the chatbot**:
   ```bash
   kubectl exec -it -n dv-k8-ns deployment/mcp-client -- python chatbot.py
   ```
   
   Or run the test suite:
   ```bash
   kubectl exec -it -n dv-k8-ns deployment/mcp-client -- python client.py
   ```

## MCP Server Endpoints

- `POST /mcp` - MCP JSON-RPC endpoint
- `GET /health` - Health check
- `GET /` - Service information

## Chatbot Commands

The interactive chatbot supports:
- `echo <text>` or `say <text>` - Echo back text
- `add <num1> <num2>` or `calculate <num1> + <num2>` - Add two numbers
- `time` or `what time is it` - Get current server time
- `server info` - Get server information
- `status` - Get server status
- `help` - Show available commands
- `exit` or `quit` - Exit the chatbot

## Test Suite

The automated test client runs these tests:
1. Initialize MCP connection
2. List available tools
3. Call echo tool
4. Call add tool
5. Call get_time tool
6. List available resources
7. Read a resource

## Local Testing

Before deploying to Kubernetes, test locally:

**Quick test with Docker Compose:**
```powershell
docker-compose up --build
```

**Or test manually:**
```powershell
# Terminal 1: Start server
cd mcp-server
docker build -t simple-mcp-server:local .
docker run -p 8080:8080 simple-mcp-server:local

# Terminal 2: Run client
cd mcp-client
docker build -t mcp-client:local .
docker run -it --rm -e MCP_SERVER_URL="http://host.docker.internal:8080" mcp-client:local python chatbot.py
```

See [LOCAL_TESTING.md](LOCAL_TESTING.md) for detailed local testing instructions.

## Learn More

- See [DEPLOYMENT.md](DEPLOYMENT.md) for detailed deployment instructions
- See [LOCAL_TESTING.md](LOCAL_TESTING.md) for local testing guide
- [ToolHive Documentation](https://docs.stacklok.com/toolhive/)
- [MCP Protocol Specification](https://modelcontextprotocol.io/)
