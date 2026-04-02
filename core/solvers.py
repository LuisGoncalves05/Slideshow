from abc import ABC, abstractmethod
from typing import Any, Generator
from core.problem import (
    Instance,
    SlideshowProblem,
    Solution,
    Orientation,
    HorizontalSlide,
    VerticalSlide,
)
from itertools import permutations
import random
import math


class Solver(ABC):
    """
    Represents a strategy for solving a problem.
    """

    _registry: dict[str, type['Solver']] = {}

    def __init__(self, instance: Instance):
        self.instance = instance

    @abstractmethod
    def solve(self) -> tuple[Solution, list[Solution]]:
        """
        Executes the strategy and returns the best solution and the list of
        solutions that lead to it.
        """

        pass

    def __init_subclass__(cls, **kwargs: object):
        """
        Adds the solver instatiation's name to the registry.
        """

        super().__init_subclass__(**kwargs)
        cls._registry[cls.__name__] = cls

    @classmethod
    def algorithms(cls):
        """
        Return the strategies available.
        """

        return list(cls._registry.keys())

    @classmethod
    def name(cls):
        """
        Return a name for this solver.
        """

        return cls.__name__

    @classmethod
    def get_solver(cls, name: str):
        """
        Returns a Solver from a name string.
        """

        try:
            return cls._registry[name]
        except KeyError:
            raise ValueError(f"Solver name '{name}' is invalid.")


class BruteForce(Solver):
    """
    Brute-force approach to the slideshow problem.
    """

    def solve(self):
        solutions = self.generate()
        best = max(solutions, key=lambda solution: solution.score)
        return best, solutions

    @staticmethod
    def _join(a: list[Any], b: list[Any]) -> Generator[Any, Any, Any]:
        if not a:
            yield b
        elif not b:
            yield a
        else:
            for rest in BruteForce._join(a[1:], b):
                yield [a[0], *rest]

            for rest in BruteForce._join(a, b[1:]):
                yield [b[0], *rest]

    def generate(self):
        """
        Create all possible slideshows, ensuring that vertical photos are paired
        together.
        """

        horizontal = [
            photo
            for photo in self.instance.photos
            if photo.orientation == Orientation.HORIZONTAL
        ]
        vertical = [
            photo
            for photo in self.instance.photos
            if photo.orientation == Orientation.VERTICAL
        ]

        solutions: list[Solution] = []

        for v in permutations(vertical):
            for h in permutations(horizontal):
                pairs = zip(v[::2], v[1::2])
                vertical_slides = [VerticalSlide(*p) for p in pairs]
                horizontal_slides = [HorizontalSlide(p) for p in h]
                solutions.extend(
                    Solution(i)
                    for i in self._join(horizontal_slides, vertical_slides)
                )

        return solutions


class HillClimbing(Solver):
    """
    Hill-climbing approach to the slideshow problem.
    """

    def __init__(self, instance: Instance, random_restarts: int = 5):
        super().__init__(instance)
        instance_size = len(self.instance.photos)
        self.neighbors_generated = None if instance_size <= 100 else 20
        self.random_restarts = random_restarts

    def solve(self):
        best, solutions = self.solve_single()
        for _ in range(self.random_restarts - 1):
            solution, trail = self.solve_single()

            # -1 used as a sentinel to separate different runs of the random restart
            solutions.append(Solution([], -1))

            solutions.extend(trail)
            if solution.score > best.score:
                best = solution

        return best, solutions

    def solve_single(self):
        """
        Executes one run of the random restart Hill-climbing algorithm.
        """

        best = Solution.random(self.instance)
        solutions: list[Solution] = []

        while True:
            solutions.append(best)
            neighbors = best.neighbors(self.neighbors_generated)

            changed = False
            for neighbor in neighbors:
                if neighbor.score > best.score:
                    best = neighbor
                    changed = True

            if not changed:
                break

        return best, solutions


class SimulatedAnnealing(Solver):
    """
    Simulated annealing approach to the slideshow problem.
    """

    def __init__(self, instance: Instance, initial_temperature: float = 1000.0):
        super().__init__(instance)
        instance_size = len(self.instance.photos)
        self.neighbors_generated = None if instance_size <= 100 else 20
        self.temperature = initial_temperature

    def solve(self):
        best = Solution.random(self.instance)
        solutions: list[Solution] = []

        while True:
            solutions.append(best)
            self.temperature = self._cooling_schedule()
            if (math.isclose(self.temperature, 0.0, abs_tol=1e-3)):
                break
            
            neighbors = best.neighbors(self.neighbors_generated)

            neighbor = random.choice(neighbors)
            delta = neighbor.score - best.score

            if delta > 0:
                # a better solution is always accepted
                best = neighbor
            else:
                # worse solution is accepted with a certain probability
                probability = math.exp(delta / self.temperature)
                if random.random() < probability:
                    best = neighbor

        return best, solutions
    
    def _cooling_schedule(self) -> float:
        """
        Cooling schedule for the simulated annealing algorithm.
        """

        return self.temperature * 0.99


class Genetic(Solver):
    """
    Genetic algorithm approach to the slideshow problem.
    """

    def solve(self):
        return Solution([], 0), [Solution([], 0)]


if __name__ == '__main__':
    from pathlib import Path
    from statistics import Analyzer

    path = Path('instances/b.txt')

    instance = SlideshowProblem.load_instance(path)
    statistics = Analyzer.analyze(instance, SimulatedAnnealing)

    print(f'Time: {statistics.time:.2f} s\nScore: {statistics.solution.score}')
    print('Evolution:', [s.score for s in statistics.evolution])
