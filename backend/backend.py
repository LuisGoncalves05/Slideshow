import json
import asyncio
from typing import Any
from pathlib import Path
from websockets.asyncio.server import ServerConnection, serve
from core.problem import Instance, SlideshowProblem
from core.solvers import Solver
from core.statistics import Analyzer, Statistics


async def handler(websocket: ServerConnection):
    async for message in websocket:
        data = json.loads(message)

        try:
            if data['type'] == 'option-request':
                await websocket.send(
                    json.dumps(
                        {
                            'type': 'option-list',
                            'instances': instances(),
                            'algorithms': Solver.algorithms(),
                        }
                    )
                )
            elif data['type'] == 'run-request':
                instance, statistics = run(data)
                print(statistics.json())
                await websocket.send(
                    json.dumps(
                        {
                            'type': 'run-results',
                            'instance': instance.json(),
                            'statistics': statistics.json(),
                        }
                    )
                )
            else:
                raise ValueError(f'Unknown message type: {data['type']}.')

        except Exception as e:
            await websocket.send(
                json.dumps({'type': 'error', 'message': str(e)})
            )
            raise e


async def main():
    async with serve(handler, 'localhost', 8765) as server:
        print('Server running on ws://localhost:8765.')
        await server.serve_forever()


def instances():
    return sorted([path.stem for path in Path('instances').glob('*.txt')])


def run(arguments: dict[str, Any]) -> tuple[Instance, Statistics]:
    instance_name: str = arguments['instance']
    algorithm_info: dict[str, Any] = arguments['algorithm']
    algorithm: str = algorithm_info['name']
    # TODO make parameters usable
    # parameters: dict[str, Any] = algorithm_info['parameters']

    if instance_name not in instances():
        raise ValueError(f"Instance '{instance_name}' not found.")

    solver = Solver.get_solver(algorithm)

    print(f'Running instance {instance_name} with algorithm {algorithm}.')

    path = Path(f'instances/{instance_name}.txt')
    instance = SlideshowProblem.load_instance(path)
    statistics = Analyzer.analyze(instance, solver)

    return instance, statistics


if __name__ == '__main__':
    asyncio.run(main())
