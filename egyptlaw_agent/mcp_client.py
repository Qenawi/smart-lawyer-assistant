import asyncio
import websockets
import json
import uuid

class MCPClient:
    def __init__(self, url="ws://localhost:8765"):
        self.url = url

    async def call(self, method, params):
        req = {
            "jsonrpc": "2.0",
            "id": str(uuid.uuid4()),
            "method": method,
            "params": params
        }

        async with websockets.connect(self.url) as ws:
            await ws.send(json.dumps(req))

            try:
                res = await ws.recv()
            except websockets.exceptions.ConnectionClosed as e:
                raise Exception(f"MCP CONNECTION CLOSED: {str(e)}")

            data = json.loads(res)

            # ALWAYS check inside result
            if "result" in data and isinstance(data["result"], dict):
                if "error" in data["result"]:
                    raise Exception(data["result"]["error"])

                return data["result"]

            # Fallback
            if "error" in data:
                raise Exception(data["error"]["message"])

            return data

    # ---- TOOLS SUPPORTED BY SERVER ----
    def answer_with_law(self, question):
        return asyncio.run(self.call("tools.answer_with_law", {"question": question}))

    # ---- (Optional stubs for future tools) ----
    def search_law(self, question):
        raise Exception("tools.search_law not implemented on server")

    def article_lookup(self, number):
        raise Exception("tools.article_lookup not implemented on server")

    def log_case(self, question, answer):
        raise Exception("tools.log_case not implemented on server")
