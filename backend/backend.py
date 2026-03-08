from typing import Any
import json
from pathlib import Path
import asyncio
from websockets.asyncio.server import ServerConnection, serve
from core.problem import SlideshowProblem
from core.solvers import BruteForce
from core.statistics import Analyzer

async def handler(websocket: ServerConnection):
    async for message in websocket:
        data = json.loads(message)

        try:
            if data['type'] == 'instance-request':
                await websocket.send(json.dumps({
                    'type': 'instance-list',
                    'instances': instances()
                }))

            elif data['type'] == 'run-request':
                await websocket.send(json.dumps({
                    'type': 'run-results',
                    'instaceDetails': [
                        {
                            'orientation': 'horizontal',
                            'tags': [
                                'sun',
                                'blue'
                            ]
                        },
                    ],
                    'results': run(data)
                }))
            else:
                raise ValueError(f"Unknown message type: {data['type']}")

        except Exception as e:
            await websocket.send(json.dumps({
                'type': 'error',
                'message': str(e)
            }))


async def main():
    async with serve(handler, "localhost", 8765) as server:
        print("Server running on ws://localhost:8765")
        await server.serve_forever()

def instances():
    return sorted([path.stem for path in Path("instances").glob("*.txt")])

def run(arguments: Any):
    instance_name: str = arguments['instance']
    algorithm: str = arguments['algorithm']['name']

    if instance_name not in instances():
        raise ValueError(f"Instance '{instance_name}' not found")
    if algorithm != 'brute-force':
        raise ValueError(f"Algorithm '{algorithm}' not found")

    path = Path(f"instances/{instance_name}.txt")
    instance = SlideshowProblem.load(path)
    statistics = Analyzer.analyze(instance, BruteForce)

    return {
        'time': statistics.time,
        'score': statistics.score,
        'evolution': statistics.evolution,
        'solution': statistics.solution.slideshow
    }

if __name__ == "__main__":
    asyncio.run(main())
