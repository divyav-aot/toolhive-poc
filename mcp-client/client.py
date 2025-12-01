#!/usr/bin/env python3
"""
Simple MCP Client implementation
This client connects to the MCP server and tests the tools
"""
import asyncio
import json
import os
import sys


async def main():
    """Main entry point for the MCP client"""
    # Get server URL from environment or use default
    server_url = os.getenv("MCP_SERVER_URL", "http://simple-mcp-server.dv-k8-ns.svc.cluster.local:8080")
    
    print(f"Connecting to MCP server at {server_url}...")
    
    # For stdio transport, we need to connect via stdio
    # In Kubernetes, we'll use HTTP transport via the service
    # For now, let's create a simple HTTP-based client
    
    try:
        # Note: The actual implementation depends on the transport type
        # For streamable-http transport, we'd use HTTP client
        # For stdio transport, we'd use stdio_client
        
        # Since ToolHive uses streamable-http, we'll use HTTP
        import httpx
        
        base_url = server_url.rstrip('/')
        
        print("Testing MCP server connection...")
        
        # Test 0: Initialize
        print("\n=== Test 0: Initializing MCP connection ===")
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{base_url}/mcp",
                json={
                    "jsonrpc": "2.0",
                    "id": 0,
                    "method": "initialize",
                    "params": {
                        "protocolVersion": "2024-11-05",
                        "capabilities": {},
                        "clientInfo": {
                            "name": "simple-mcp-client",
                            "version": "1.0.0"
                        }
                    }
                }
            )
            if response.status_code == 200:
                result = response.json()
                print(f"Initialize result: {json.dumps(result, indent=2)}")
            else:
                print(f"Error: {response.status_code} - {response.text}")
        
        # Test 1: List tools
        print("\n=== Test 1: Listing available tools ===")
        async with httpx.AsyncClient(timeout=30.0) as client:
            # MCP over HTTP uses JSON-RPC
            response = await client.post(
                f"{base_url}/mcp",
                json={
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "tools/list",
                    "params": {}
                }
            )
            if response.status_code == 200:
                result = response.json()
                print(f"Tools available: {json.dumps(result, indent=2)}")
            else:
                print(f"Error: {response.status_code} - {response.text}")
        
        # Test 2: Call echo tool
        print("\n=== Test 2: Calling echo tool ===")
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{base_url}/mcp",
                json={
                    "jsonrpc": "2.0",
                    "id": 2,
                    "method": "tools/call",
                    "params": {
                        "name": "echo",
                        "arguments": {
                            "text": "Hello from MCP Client!"
                        }
                    }
                }
            )
            if response.status_code == 200:
                result = response.json()
                print(f"Echo result: {json.dumps(result, indent=2)}")
            else:
                print(f"Error: {response.status_code} - {response.text}")
        
        # Test 3: Call add tool
        print("\n=== Test 3: Calling add tool ===")
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{base_url}/mcp",
                json={
                    "jsonrpc": "2.0",
                    "id": 3,
                    "method": "tools/call",
                    "params": {
                        "name": "add",
                        "arguments": {
                            "a": 10,
                            "b": 20
                        }
                    }
                }
            )
            if response.status_code == 200:
                result = response.json()
                print(f"Add result: {json.dumps(result, indent=2)}")
            else:
                print(f"Error: {response.status_code} - {response.text}")
        
        # Test 4: Call get_time tool
        print("\n=== Test 4: Calling get_time tool ===")
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{base_url}/mcp",
                json={
                    "jsonrpc": "2.0",
                    "id": 4,
                    "method": "tools/call",
                    "params": {
                        "name": "get_time",
                        "arguments": {}
                    }
                }
            )
            if response.status_code == 200:
                result = response.json()
                print(f"Time result: {json.dumps(result, indent=2)}")
            else:
                print(f"Error: {response.status_code} - {response.text}")
        
        # Test 5: List resources
        print("\n=== Test 5: Listing available resources ===")
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{base_url}/mcp",
                json={
                    "jsonrpc": "2.0",
                    "id": 5,
                    "method": "resources/list",
                    "params": {}
                }
            )
            if response.status_code == 200:
                result = response.json()
                print(f"Resources available: {json.dumps(result, indent=2)}")
            else:
                print(f"Error: {response.status_code} - {response.text}")
        
        # Test 6: Read a resource
        print("\n=== Test 6: Reading server://info resource ===")
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{base_url}/mcp",
                json={
                    "jsonrpc": "2.0",
                    "id": 6,
                    "method": "resources/read",
                    "params": {
                        "uri": "server://info"
                    }
                }
            )
            if response.status_code == 200:
                result = response.json()
                print(f"Resource content: {json.dumps(result, indent=2)}")
            else:
                print(f"Error: {response.status_code} - {response.text}")
        
        print("\n=== All tests completed ===")
        
    except Exception as e:
        print(f"Error connecting to MCP server: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())

