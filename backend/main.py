import asyncio
import json
from websockets.asyncio.server import ServerConnection, serve

async def handler(websocket: ServerConnection) -> None:
    async for message in websocket:
        data = json.loads(message)
        if data['type'] == 'instance-request':
            await websocket.send(json.dumps({
                'type': 'instance-list',
                'instances': ['a', 'b', 'c']
            }))
        else:
            await websocket.send(json.dumps({
                'type': 'error'
            }))


async def main() -> None:
    async with serve(handler, "localhost", 8765) as server:
        print("Server running on ws://localhost:8765")
        await server.serve_forever()


if __name__ == "__main__":
    asyncio.run(main())
