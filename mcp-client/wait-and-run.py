#!/usr/bin/env python3
"""
Wait for MCP server to be ready, then run chatbot
This script retries connection to the server before starting the chatbot
"""
import asyncio
import os
import sys
import time
from chatbot import MCPClient, ChatBot


async def wait_for_server(server_url: str, max_retries: int = 30, retry_delay: int = 2):
    """Wait for the MCP server to be ready"""
    print(f"Waiting for MCP server at {server_url}...")
    
    for attempt in range(max_retries):
        try:
            import httpx
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(f"{server_url}/health")
                if response.status_code == 200:
                    print(f"✅ Server is ready!")
                    return True
        except Exception as e:
            if attempt < max_retries - 1:
                print(f"⏳ Server not ready yet (attempt {attempt + 1}/{max_retries}), retrying in {retry_delay}s...")
                await asyncio.sleep(retry_delay)
            else:
                print(f"❌ Server not available after {max_retries} attempts: {e}")
                return False
    
    return False


async def main():
    """Main entry point"""
    server_url = os.getenv("MCP_SERVER_URL", "http://simple-mcp-server.dv-k8-ns.svc.cluster.local:8080")
    
    # Wait for server to be ready
    if not await wait_for_server(server_url):
        print("Failed to connect to server. Exiting.")
        sys.exit(1)
    
    # Now start the chatbot
    print(f"Starting chatbot...")
    mcp_client = MCPClient(server_url)
    chatbot = ChatBot(mcp_client)
    
    if await chatbot.initialize():
        await chatbot.run()
    else:
        print("Failed to initialize chatbot. Please check the MCP server connection.")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())

