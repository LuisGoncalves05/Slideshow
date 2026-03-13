from typing import Any
import json
from pathlib import Path
import asyncio
from websockets.asyncio.server import ServerConnection, serve
from core.problem import SlideshowProblem
from core.solvers import BruteForce, HillClimbing, SimulatedAnnealing, Genetic
from core.statistics import Analyzer

ALGORITHMS = ["brute-force", "hill-climbing", "simulated-annealing", "genetic"]

async def handler(websocket: ServerConnection):
    async for message in websocket:
        data = json.loads(message)

        try:
            if data["type"] == "option-request":
                await websocket.send(
                    json.dumps(
                        {
                            "type": "option-list",
                            "instances": instances(),
                            "algorithms": ALGORITHMS
                        }
                    )
                )

            elif data["type"] == "run-request":
                details, results = run(data)
                await websocket.send(
                    json.dumps(
                        {
                            "type": "run-results",
                            "instaceDetails": details,
                            "results": results,
                        }
                    )
                )
            else:
                raise ValueError(f"Unknown message type: {data['type']}")

        except Exception as e:
            await websocket.send(json.dumps({"type": "error", "message": str(e)}))


async def main():
    async with serve(handler, "localhost", 8765) as server:
        print("Server running on ws://localhost:8765")
        await server.serve_forever()


def instances():
    return sorted([path.stem for path in Path("instances").glob("*.txt")])

def run(arguments: dict[str, Any]) -> tuple[list[dict[str, int | str | list[str]]], dict[str, Any]]:
    instance_name: str = arguments["instance"]
    algorithm: str = arguments["algorithm"]["name"]

    if instance_name not in instances():
        raise ValueError(f"Instance '{instance_name}' not found")

    solver = None
    match algorithm:
        case "brute-force":
            solver = BruteForce
        case "hill-climbing":
            solver = HillClimbing
        case "simulated-annealing":
            solver = SimulatedAnnealing
        case "genetic":
            solver = Genetic
        case _:
            raise ValueError(f"Algorithm '{algorithm}' not found")

    print(f"Running instance {instance_name} with algorithm {algorithm}.")

    path = Path(f"instances/{instance_name}.txt")
    instance = SlideshowProblem.load(path)
    statistics = Analyzer.analyze(instance, solver)
    results: dict[str, str | float | list[int] | list[tuple[float, list[int]]]] = {
        "algorithm": algorithm,
        "time": statistics.time,
        "score": statistics.score,
        "evolution": [
            (score, solution.slideshow) for score, solution in statistics.evolution
        ],
        "solution": statistics.solution.slideshow,
    }

    return instance.to_dict(), results


if __name__ == "__main__":
    asyncio.run(main())
