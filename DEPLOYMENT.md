# MCP Server and Client Deployment Guide

This guide will help you deploy a simple MCP server and chatbot client to your Kubernetes cluster using ToolHive.

## Understanding Registry Values

Before building images, you need to understand what registry values to use:

### What is `yourusername`?

`yourusername` is your username on the container registry platform:
- **Docker Hub**: Your Docker Hub username (e.g., `johndoe`)
- **GitHub Container Registry**: Your GitHub username (e.g., `johndoe`)
- This is the part that identifies you on the platform

### What is `your-registry`?

`your-registry` is the **full path** to your container registry, including your username:

**Common Examples:**

| Platform | Registry Format | Example |
|----------|----------------|---------|
| Docker Hub | `docker.io/yourusername` | `docker.io/johndoe` |
| GitHub Container Registry | `ghcr.io/yourusername` | `ghcr.io/johndoe` |
| Google Container Registry | `gcr.io/your-project-id` | `gcr.io/my-project` |
| Amazon ECR | `your-account-id.dkr.ecr.region.amazonaws.com` | `123456789.dkr.ecr.us-east-1.amazonaws.com` |
| Azure Container Registry | `your-registry.azurecr.io` | `myregistry.azurecr.io` |

**In the build command:**
```powershell
$env:REGISTRY="docker.io/yourusername"  # Replace 'yourusername' with YOUR actual username
```

**In the push command:**
```bash
docker push docker.io/yourusername/simple-mcp-server:latest  # Replace 'yourusername' with YOUR actual username
```

## Prerequisites

1. Kubernetes cluster with ToolHive Operator installed
2. `kubectl` configured to access your cluster
3. Docker (or container registry access) to build and push images
4. Access to namespace `dv-k8-ns`
5. A container registry account (Docker Hub, GitHub, etc.)

## Step 1: Authenticate with Container Registry

### Option A: GitHub Container Registry (Recommended - Free)

If you have a GitHub account, this is the easiest option:

1. **Create a GitHub Personal Access Token:**
   - Go to: https://github.com/settings/tokens
   - Click "Generate new token" → "Generate new token (classic)"
   - Name it "Docker Push"
   - Select scopes: `write:packages`, `read:packages`
   - Click "Generate token" and **copy it immediately**

2. **Login to GitHub Container Registry:**
   ```powershell
   # Replace YOUR_GITHUB_USERNAME and YOUR_TOKEN with your actual values
   $GITHUB_USERNAME = "YOUR_GITHUB_USERNAME"
   $GITHUB_TOKEN = "YOUR_TOKEN"
   echo $GITHUB_TOKEN | docker login ghcr.io -u $GITHUB_USERNAME --password-stdin
   ```

   Or on Linux/Mac:
   ```bash
   echo YOUR_TOKEN | docker login ghcr.io -u YOUR_GITHUB_USERNAME --password-stdin
   ```

### Option B: Docker Hub

If you prefer Docker Hub:

1. Create a free account at https://hub.docker.com
2. Login: `docker login`
3. Use `docker.io/yourusername` as your registry

## Step 0: Test Locally (Recommended)

Before deploying to Kubernetes, test everything locally. See [LOCAL_TESTING.md](LOCAL_TESTING.md) for detailed instructions.

**Quick local test with Docker Compose:**
```powershell
# From project root
docker-compose up --build
```

This will start both server and client. You can interact with the chatbot in the terminal.

## Step 2: Build Docker Images

### Build MCP Server Image

**Option 1: Using the build script (recommended)**

On Windows PowerShell:
```powershell
# For GitHub Container Registry (replace 'yourusername' with your GitHub username):
$env:REGISTRY="ghcr.io/yourusername"
.\build.ps1

# Or for Docker Hub:
$env:REGISTRY="docker.io/yourusername"
.\build.ps1
```

On Linux/Mac:
```bash
# Set your registry (replace 'yourusername' with your actual username)
export REGISTRY="docker.io/yourusername"
./build.sh

# Or for GitHub Container Registry:
export REGISTRY="ghcr.io/yourusername"
./build.sh
```

**Option 2: Manual build**

```bash
cd mcp-server
docker build -t docker.io/yourusername/simple-mcp-server:latest .
docker push docker.io/yourusername/simple-mcp-server:latest
```

Replace `yourusername` with your actual Docker Hub username (or use `ghcr.io/yourusername` for GitHub).

### Build MCP Client Image

**Using the build script:**
The build script builds both images. After running it, push both:

**For GitHub Container Registry:**
```powershell
docker push ghcr.io/yourusername/simple-mcp-server:latest
docker push ghcr.io/yourusername/mcp-client:latest
```

**For Docker Hub:**
```powershell
docker push docker.io/yourusername/simple-mcp-server:latest
docker push docker.io/yourusername/mcp-client:latest
```

> **Note:** If you get "denied: requested access to the resource is denied", make sure you:
> - Are logged in: `docker login ghcr.io` (for GitHub) or `docker login` (for Docker Hub)
> - Have the correct username
> - For GitHub: Your token has `write:packages` permission

**Manual build:**
```bash
cd mcp-client
docker build -t docker.io/yourusername/mcp-client:latest .
docker push docker.io/yourusername/mcp-client:latest
```

## Step 3: Update Kubernetes Manifests

Update the image references in the Kubernetes manifests:

1. Edit `k8s/mcpserver.yaml` and replace `your-registry/simple-mcp-server:latest` with your actual image
   - Example for GitHub: `ghcr.io/yourusername/simple-mcp-server:latest`
   - Example for Docker Hub: `docker.io/yourusername/simple-mcp-server:latest`

2. Edit `k8s/mcpclient-deployment.yaml` and replace `your-registry/mcp-client:latest` with your actual image
   - Example for GitHub: `ghcr.io/yourusername/mcp-client:latest`
   - Example for Docker Hub: `docker.io/yourusername/mcp-client:latest`

> **Important for GitHub Container Registry:** If your images are private, you'll need to configure image pull secrets in Kubernetes. See the troubleshooting section below.

## Step 4: Deploy MCP Server

Deploy the MCP server using ToolHive's MCPServer CRD:

```bash
kubectl apply -f k8s/mcpserver.yaml
```

Verify the deployment:

```bash
kubectl get mcpserver -n dv-k8-ns
kubectl get pods -n dv-k8-ns -l app=simple-mcp-server
kubectl get svc -n dv-k8-ns -l app=simple-mcp-server
```

## Step 5: Deploy MCP Client

Deploy the MCP client:

```bash
kubectl apply -f k8s/mcpclient-deployment.yaml
```

Verify the deployment:

```bash
kubectl get deployment -n dv-k8-ns mcp-client
kubectl get pods -n dv-k8-ns -l app=mcp-client
```

## Step 6: Test the Connection

### Check Pod Logs

View the MCP client logs to see the test results:

```bash
kubectl logs -n dv-k8-ns -l app=mcp-client --tail=100
```

### Run the Chatbot Interactively

The default client is now a chatbot. To interact with it:

```bash
kubectl exec -it -n dv-k8-ns deployment/mcp-client -- python chatbot.py
```

The chatbot supports commands like:
- `echo <text>` - Echo back text
- `add <num1> <num2>` - Add two numbers
- `time` - Get current server time
- `server info` - Get server information
- `status` - Get server status
- `help` - Show available commands
- `exit` - Exit the chatbot

### Run Tests Instead

If you want to run the automated test suite instead:

```bash
kubectl exec -it -n dv-k8-ns deployment/mcp-client -- python client.py
```

### Test Server Directly

Test the MCP server health endpoint:

```bash
kubectl port-forward -n dv-k8-ns svc/simple-mcp-server 8080:8080
curl http://localhost:8080/health
```

## Step 7: Verify ToolHive Integration

Check that ToolHive operator has created the necessary resources:

```bash
# Check MCPServer resource
kubectl describe mcpserver simple-mcp-server -n dv-k8-ns

# Check pods created by ToolHive
kubectl get pods -n dv-k8-ns | grep simple-mcp-server

# Check services
kubectl get svc -n dv-k8-ns | grep simple-mcp-server
```

## Troubleshooting

### MCP Server Not Starting

1. Check pod logs:
   ```bash
   kubectl logs -n dv-k8-ns -l app=simple-mcp-server
   ```

2. Check MCPServer resource status:
   ```bash
   kubectl describe mcpserver simple-mcp-server -n dv-k8-ns
   ```

### Client Cannot Connect

1. Verify the service exists:
   ```bash
   kubectl get svc -n dv-k8-ns simple-mcp-server
   ```

2. Check service endpoints:
   ```bash
   kubectl get endpoints -n dv-k8-ns simple-mcp-server
   ```

3. Test connectivity from client pod:
   ```bash
   kubectl exec -it -n dv-k8-ns deployment/mcp-client -- curl http://simple-mcp-server.dv-k8-ns.svc.cluster.local:8080/health
   ```

### Image Pull Errors

If you see image pull errors, ensure:
- Images are pushed to the registry
- Image pull secrets are configured if using private registry
- Image names in manifests match the pushed images

**For GitHub Container Registry Private Images:**

You have two options:

**Option 1: Make Images Public (Easiest - Recommended)**

1. Go to https://github.com/YOUR_USERNAME?tab=packages
2. Click on your package (e.g., `simple-mcp-server`)
3. Click "Package settings"
4. Scroll to "Danger Zone" → "Change visibility" → "Public"
5. Repeat for `mcp-client` package
6. Delete and redeploy:
   ```powershell
   kubectl delete -f k8s/mcpserver.yaml
   kubectl apply -f k8s/mcpserver.yaml
   ```

**Option 2: Use Image Pull Secret (Keep Images Private)**

1. Create the secret:
   ```powershell
   $GITHUB_USERNAME = "YOUR_GITHUB_USERNAME"
   $GITHUB_TOKEN = "YOUR_GITHUB_TOKEN"
   kubectl create secret docker-registry ghcr-secret `
     --docker-server=ghcr.io `
     --docker-username=$GITHUB_USERNAME `
     --docker-password=$GITHUB_TOKEN `
     --namespace=dv-k8-ns
   ```

2. Add secret to service account (ToolHive uses default service account):
   ```powershell
   kubectl patch serviceaccount default -n dv-k8-ns -p '{"imagePullSecrets":[{"name":"ghcr-secret"}]}'
   ```

3. Delete pods to force recreation:
   ```powershell
   kubectl delete pods -n dv-k8-ns -l app=simple-mcp-server
   ```

**Quick Fix Script:**

Use the provided script:
```powershell
# Make images public (then run this)
.\k8s\fix-deployment.ps1 -MakePublic

# Or use image pull secret
.\k8s\fix-deployment.ps1 -GitHubUsername "divyav-aot" -GitHubToken "YOUR_TOKEN"
```

## Quick Reference: Complete Example

Here's a complete example using GitHub Container Registry (replace `johndoe` with your actual GitHub username):

```powershell
# 1. Authenticate with GitHub
$GITHUB_USERNAME = "johndoe"
$GITHUB_TOKEN = "YOUR_GITHUB_TOKEN"  # Get from https://github.com/settings/tokens
echo $GITHUB_TOKEN | docker login ghcr.io -u $GITHUB_USERNAME --password-stdin

# 2. Build images
$env:REGISTRY="ghcr.io/johndoe"
.\build.ps1

# 3. Push images
docker push ghcr.io/johndoe/simple-mcp-server:latest
docker push ghcr.io/johndoe/mcp-client:latest

# 4. Update k8s/mcpserver.yaml: change image to ghcr.io/johndoe/simple-mcp-server:latest
# 5. Update k8s/mcpclient-deployment.yaml: change image to ghcr.io/johndoe/mcp-client:latest

# 6. Deploy
kubectl apply -f k8s/mcpserver.yaml
kubectl apply -f k8s/mcpclient-deployment.yaml

# 7. Use the chatbot
kubectl exec -it -n dv-k8-ns deployment/mcp-client -- python chatbot.py
```

**For Docker Hub (if you have an account):**

```powershell
# 1. Login
docker login

# 2. Build images
$env:REGISTRY="docker.io/johndoe"
.\build.ps1

# 3. Push images
docker push docker.io/johndoe/simple-mcp-server:latest
docker push docker.io/johndoe/mcp-client:latest

# Continue with steps 4-7 above, using docker.io/johndoe instead of ghcr.io/johndoe
```

## Cleanup

To remove all resources:

```bash
kubectl delete -f k8s/mcpclient-deployment.yaml
kubectl delete -f k8s/mcpserver.yaml
```

