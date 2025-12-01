#!/usr/bin/env python3
"""
Simple MCP Server implementation with HTTP transport
This server provides basic tools and resources for testing with ToolHive
Uses JSON-RPC over HTTP for MCP protocol
"""
import json
import os
from datetime import datetime
from typing import Any, Dict, List

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

# Create FastAPI app
app = FastAPI(title="Simple MCP Server")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Available tools
TOOLS = {
    "echo": {
        "name": "echo",
        "description": "Echo back the input text",
        "inputSchema": {
            "type": "object",
            "properties": {
                "text": {
                    "type": "string",
                    "description": "The text to echo back"
                }
            },
            "required": ["text"]
        }
    },
    "add": {
        "name": "add",
        "description": "Add two numbers together",
        "inputSchema": {
            "type": "object",
            "properties": {
                "a": {"type": "number", "description": "First number"},
                "b": {"type": "number", "description": "Second number"}
            },
            "required": ["a", "b"]
        }
    },
    "get_time": {
        "name": "get_time",
        "description": "Get the current server time",
        "inputSchema": {
            "type": "object",
            "properties": {}
        }
    }
}

# Available resources
RESOURCES = {
    "server://info": {
        "uri": "server://info",
        "name": "Server Information",
        "description": "Information about the MCP server",
        "mimeType": "application/json"
    },
    "server://status": {
        "uri": "server://status",
        "name": "Server Status",
        "description": "Current status of the MCP server",
        "mimeType": "text/plain"
    }
}


def handle_tool_call(name: str, arguments: Dict[str, Any] | None) -> Dict[str, Any]:
    """Handle tool calls"""
    if name == "echo":
        text = arguments.get("text", "") if arguments else ""
        return {
            "content": [
                {
                    "type": "text",
                    "text": f"Echo: {text}"
                }
            ]
        }
    
    elif name == "add":
        a = arguments.get("a", 0) if arguments else 0
        b = arguments.get("b", 0) if arguments else 0
        result = a + b
        return {
            "content": [
                {
                    "type": "text",
                    "text": f"Result: {a} + {b} = {result}"
                }
            ]
        }
    
    elif name == "get_time":
        current_time = datetime.now().isoformat()
        return {
            "content": [
                {
                    "type": "text",
                    "text": f"Current server time: {current_time}"
                }
            ]
        }
    
    else:
        raise ValueError(f"Unknown tool: {name}")


def handle_read_resource(uri: str) -> str:
    """Read a resource"""
    if uri == "server://info":
        return json.dumps({
            "name": "simple-mcp-server",
            "version": "1.0.0",
            "description": "A simple MCP server for testing ToolHive",
            "tools": list(TOOLS.keys()),
            "resources": list(RESOURCES.keys())
        }, indent=2)
    
    elif uri == "server://status":
        return "Server is running and healthy!"
    
    else:
        raise ValueError(f"Unknown resource: {uri}")


@app.post("/mcp")
async def mcp_endpoint(request: Request):
    """Handle MCP JSON-RPC requests"""
    try:
        body = await request.json()
        
        # Extract JSON-RPC fields
        jsonrpc = body.get("jsonrpc", "2.0")
        method = body.get("method", "")
        params = body.get("params", {})
        request_id = body.get("id")
        
        result = None
        error = None
        
        # Handle different MCP methods
        if method == "initialize":
            result = {
                "protocolVersion": "2024-11-05",
                "capabilities": {
                    "tools": {},
                    "resources": {}
                },
                "serverInfo": {
                    "name": "simple-mcp-server",
                    "version": "1.0.0"
                }
            }
        
        elif method == "tools/list":
            result = {
                "tools": list(TOOLS.values())
            }
        
        elif method == "tools/call":
            tool_name = params.get("name", "")
            arguments = params.get("arguments", {})
            try:
                result = handle_tool_call(tool_name, arguments)
            except Exception as e:
                error = {
                    "code": -32603,
                    "message": str(e)
                }
        
        elif method == "resources/list":
            result = {
                "resources": list(RESOURCES.values())
            }
        
        elif method == "resources/read":
            uri = params.get("uri", "")
            try:
                content = handle_read_resource(uri)
                result = {
                    "contents": [
                        {
                            "uri": uri,
                            "mimeType": RESOURCES.get(uri, {}).get("mimeType", "text/plain"),
                            "text": content
                        }
                    ]
                }
            except Exception as e:
                error = {
                    "code": -32603,
                    "message": str(e)
                }
        
        else:
            error = {
                "code": -32601,
                "message": f"Method not found: {method}"
            }
        
        # Build response
        response = {
            "jsonrpc": jsonrpc,
            "id": request_id
        }
        
        if error:
            response["error"] = error
        else:
            response["result"] = result
        
        return JSONResponse(response)
    
    except Exception as e:
        return JSONResponse({
            "jsonrpc": "2.0",
            "id": None,
            "error": {
                "code": -32700,
                "message": f"Parse error: {str(e)}"
            }
        }, status_code=400)


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "simple-mcp-server"}


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "service": "simple-mcp-server",
        "version": "1.0.0",
        "endpoints": {
            "mcp": "/mcp",
            "health": "/health"
        }
    }


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", "8080"))
    uvicorn.run(app, host="0.0.0.0", port=port)

