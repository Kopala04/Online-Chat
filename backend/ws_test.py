import asyncio, json
import websockets

TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIyIiwiaWF0IjoxNzY2ODQxOTQ5LCJleHAiOjE3NjY4NDM3NDl9.P20btzdBbHx1hrHtbYsFjKT3tvJcGqFIsRWA8BxEbNQ"
CONV_ID = 1  # <-- replace if your conversation_id is different

async def main():
    uri = f"ws://localhost:8000/ws?token={TOKEN}"
    async with websockets.connect(uri) as ws:
        await ws.send(json.dumps({
            "type": "message.send",
            "conversation_id": CONV_ID,
            "temp_id": 1,
            "body": "yo sandro 👋 (from user 2)"
        }))
        # print a few incoming events then exit
        for _ in range(3):
            print("RECV:", await ws.recv())

asyncio.run(main())
