#!/usr/bin/env python3
"""
Simple Chatbot MCP Client
An interactive chatbot that uses the MCP server tools and resources
"""
import asyncio
import json
import os
import re
import sys
from typing import Optional

import httpx


class MCPClient:
    """MCP Client for communicating with the MCP server"""
    
    def __init__(self, server_url: str):
        self.server_url = server_url.rstrip('/')
        self.request_id = 0
    
    def _next_id(self) -> int:
        """Get next request ID"""
        self.request_id += 1
        return self.request_id
    
    async def _call(self, method: str, params: dict) -> dict:
        """Make an MCP JSON-RPC call"""
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{self.server_url}/mcp",
                json={
                    "jsonrpc": "2.0",
                    "id": self._next_id(),
                    "method": method,
                    "params": params
                }
            )
            if response.status_code == 200:
                result = response.json()
                if "error" in result:
                    raise Exception(f"MCP Error: {result['error']}")
                return result.get("result", {})
            else:
                raise Exception(f"HTTP Error: {response.status_code} - {response.text}")
    
    async def initialize(self):
        """Initialize MCP connection"""
        return await self._call("initialize", {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": {
                "name": "mcp-chatbot",
                "version": "1.0.0"
            }
        })
    
    async def list_tools(self) -> list:
        """List available tools"""
        result = await self._call("tools/list", {})
        return result.get("tools", [])
    
    async def call_tool(self, name: str, arguments: dict) -> str:
        """Call a tool and return the result text"""
        result = await self._call("tools/call", {
            "name": name,
            "arguments": arguments
        })
        # Extract text from content
        content = result.get("content", [])
        if content and len(content) > 0:
            return content[0].get("text", str(result))
        return str(result)
    
    async def list_resources(self) -> list:
        """List available resources"""
        result = await self._call("resources/list", {})
        return result.get("resources", [])
    
    async def read_resource(self, uri: str) -> str:
        """Read a resource"""
        result = await self._call("resources/read", {"uri": uri})
        contents = result.get("contents", [])
        if contents and len(contents) > 0:
            return contents[0].get("text", str(result))
        return str(result)


class ChatBot:
    """Simple chatbot that uses MCP tools"""
    
    def __init__(self, mcp_client: MCPClient):
        self.mcp = mcp_client
        self.tools = []
        self.resources = []
    
    async def initialize(self):
        """Initialize the chatbot and load tools/resources"""
        print("🤖 Initializing chatbot...")
        try:
            await self.mcp.initialize()
            self.tools = await self.mcp.list_tools()
            self.resources = await self.mcp.list_resources()
            print(f"✅ Connected! Available tools: {len(self.tools)}, Resources: {len(self.resources)}")
            return True
        except Exception as e:
            print(f"❌ Failed to initialize: {e}")
            return False
    
    def _extract_numbers(self, text: str) -> list[float]:
        """Extract numbers from text"""
        numbers = re.findall(r'-?\d+\.?\d*', text)
        return [float(n) for n in numbers]
    
    def _parse_command(self, user_input: str) -> Optional[dict]:
        """Parse user input and determine which tool to call"""
        user_input_lower = user_input.lower().strip()
        
        # Help command
        if user_input_lower in ['help', '?', 'commands']:
            return {"type": "help"}
        
        # Exit command
        if user_input_lower in ['exit', 'quit', 'bye']:
            return {"type": "exit"}
        
        # Time command
        if any(word in user_input_lower for word in ['time', 'what time', 'current time', 'now']):
            return {"type": "tool", "name": "get_time", "arguments": {}}
        
        # Echo command
        if user_input_lower.startswith('echo ') or user_input_lower.startswith('say '):
            text = user_input[5:].strip() if user_input_lower.startswith('echo ') else user_input[4:].strip()
            return {"type": "tool", "name": "echo", "arguments": {"text": text}}
        
        # Math/Add command
        numbers = self._extract_numbers(user_input)
        if len(numbers) >= 2 and any(word in user_input_lower for word in ['add', 'plus', '+', 'sum', 'calculate']):
            return {"type": "tool", "name": "add", "arguments": {"a": numbers[0], "b": numbers[1]}}
        
        # Resource commands
        if 'info' in user_input_lower or 'information' in user_input_lower:
            if 'server' in user_input_lower:
                return {"type": "resource", "uri": "server://info"}
        
        if 'status' in user_input_lower:
            return {"type": "resource", "uri": "server://status"}
        
        # Default: try echo
        return {"type": "tool", "name": "echo", "arguments": {"text": user_input}}
    
    async def process_message(self, user_input: str) -> str:
        """Process user message and return response"""
        command = self._parse_command(user_input)
        
        if command["type"] == "help":
            help_text = "Available commands:\n"
            help_text += "  • 'echo <text>' or 'say <text>' - Echo back text\n"
            help_text += "  • 'add <num1> <num2>' or 'calculate <num1> + <num2>' - Add two numbers\n"
            help_text += "  • 'time' or 'what time is it' - Get current server time\n"
            help_text += "  • 'server info' - Get server information\n"
            help_text += "  • 'status' - Get server status\n"
            help_text += "  • 'help' - Show this help message\n"
            help_text += "  • 'exit' or 'quit' - Exit the chatbot\n"
            return help_text
        
        if command["type"] == "exit":
            return "Goodbye! 👋"
        
        if command["type"] == "tool":
            try:
                result = await self.mcp.call_tool(command["name"], command["arguments"])
                return result
            except Exception as e:
                return f"❌ Error calling tool: {e}"
        
        if command["type"] == "resource":
            try:
                result = await self.mcp.read_resource(command["uri"])
                return result
            except Exception as e:
                return f"❌ Error reading resource: {e}"
        
        return "I didn't understand that. Type 'help' for available commands."
    
    async def run(self):
        """Run the interactive chatbot"""
        print("\n" + "="*60)
        print("🤖 MCP Chatbot - Interactive Chat Interface")
        print("="*60)
        print("Type 'help' for available commands, 'exit' to quit\n")
        
        while True:
            try:
                user_input = input("You: ").strip()
                
                if not user_input:
                    continue
                
                response = await self.process_message(user_input)
                print(f"Bot: {response}\n")
                
                if response == "Goodbye! 👋":
                    break
                    
            except KeyboardInterrupt:
                print("\n\nGoodbye! 👋")
                break
            except EOFError:
                print("\n\nGoodbye! 👋")
                break
            except Exception as e:
                print(f"❌ Error: {e}\n")


async def main():
    """Main entry point"""
    server_url = os.getenv("MCP_SERVER_URL", "http://simple-mcp-server.dv-k8-ns.svc.cluster.local:8080")
    
    print(f"Connecting to MCP server at {server_url}...")
    
    mcp_client = MCPClient(server_url)
    chatbot = ChatBot(mcp_client)
    
    if await chatbot.initialize():
        await chatbot.run()
    else:
        print("Failed to start chatbot. Please check the MCP server connection.")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())

