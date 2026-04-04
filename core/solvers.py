import random
from abc import ABC, abstractmethod
from itertools import permutations
from typing import Any, Generator, Optional
from itertools import permutations
import random
import math

from core.problem import (
    HorizontalSlide,
    Instance,
    Orientation,
    SlideshowProblem,
    Solution,
    VerticalSlide,
)


class Solver(ABC):
    """
    Represents a strategy for solving a problem.
    """

    _registry: dict[str, type["Solver"]] = {}

    def __init__(self, instance: Instance, parameters: dict[str, Any]):
        self.instance = instance

    @abstractmethod
    def solve(self) -> tuple[Solution, list[int]]:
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
        solutions = self._generate()
        best = max(solutions, key=lambda solution: solution.score)
        scores = [solution.score for solution in solutions]
        return best, scores

    @staticmethod
    def _join(a: list[Any], b: list[Any]) -> Generator[Any, Any, Any]:
        """
        Returns all permutations of elements of the lists a and b maintaining
        the order of elements within the lists.
        """
        if not a:
            yield b
        elif not b:
            yield a
        else:
            for rest in BruteForce._join(a[1:], b):
                yield [a[0], *rest]

            for rest in BruteForce._join(a, b[1:]):
                yield [b[0], *rest]

    def _generate(self):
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

    def __init__(self, instance: Instance, parameters: dict[str, Any]):
        super().__init__(instance, parameters)
        instance_size = len(self.instance.photos)
        self.neighbors_generated: Optional[int] = (
            None if instance_size <= 20 else int(parameters["neighbors"])
        )
        self.random_restarts: int = int(parameters["restarts"])

    def solve(self):
        best, scores = self._solve_single()
        for _ in range(self.random_restarts - 1):
            solution, trail = self._solve_single()
            # Score of -1 is used as a sentinel to separate different runs of
            # the random restart.
            scores.append(-1)
            scores.extend(trail)
            if solution.score > best.score:
                best = solution

        return best, scores

    def _solve_single(self):
        """
        Executes one run of the random restart Hill-climbing algorithm.
        """

        best = Solution.random(self.instance)
        scores: list[int] = []

        while True:
            scores.append(best.score)
            neighbors = best.neighbors(self.neighbors_generated)

            changed = False
            for neighbor in neighbors:
                if neighbor.score > best.score:
                    best = neighbor
                    changed = True

            if not changed:
                break

        return best, scores


class SimulatedAnnealing(Solver):
    """
    Simulated annealing approach to the slideshow problem.
    """

    def __init__(self, instance: Instance, parameters: dict[str, Any]):
        super().__init__(instance, parameters)
        instance_size = len(self.instance.photos)
        self.neighbors_generated = None if instance_size <= 100 else 20
        self.temperature = float(parameters["temperature"])
        self.cooling_factor = float(parameters["cooling"])
        self.temperature_tolerance = float(parameters["tolerance"])

    def solve(self):
        best = Solution.random(self.instance)
        scores: list[int] = []

        step = 5 
        while True:
            scores.append(best.score)
            self.temperature = self._cooling_schedule()
            if (math.isclose(self.temperature, 0.0, abs_tol=self.temperature_tolerance)):
                break
            
            neighbor = best
            for _ in range(step):
                vertical = random.choice([True, False])
                if vertical:
                    swaps = neighbor.swap_n_vertical(1)
                else:
                    swaps = neighbor.swap_n_slides(1)
                        
                if len(swaps) == 0: # no valid swap in instance
                    continue

                neighbor = swaps[0]
            
            delta = neighbor.score - best.score

            if delta > 0:
                # a better solution is always accepted
                best = neighbor
            else:
                # worse solution is accepted with a certain probability
                probability = math.exp(delta / self.temperature)
                if random.random() < probability:
                    best = neighbor

        return best, scores
    
    def _cooling_schedule(self) -> float:
        """
        Cooling schedule for the simulated annealing algorithm.
        """

        return self.temperature * self.cooling_factor


class Genetic(Solver):
    """
    Genetic algorithm approach to the slideshow problem.
    """

    def __init__(self, instance: Instance, parameters: dict[str, Any]):
        super().__init__(instance, parameters)

        self.population_size: int = int(parameters["population"])
        self.sample_size: int = int(parameters["sample"])
        self.neighbors: Optional[int] = (
            None if len(instance.photos) <= 20 else int(parameters["neighbors"])
        )
        self.plateau_limit: int = int(parameters["plateau"])

    def solve(self):
        population = [
            Solution.random(self.instance) for _ in range(self.population_size)
        ]

        best = population[0]
        scores = [best.score]
        iterations_without_improvement = 0

        while iterations_without_improvement < self.plateau_limit:
            iterations_without_improvement += 1

            offspring: list[Solution] = []
            for i in range(0, self.population_size, 2):
                a, b = population[i].crossover(population[i + 1])

                try:
                    an = a.neighbors(self.neighbors)
                except ValueError:
                    an = a.neighbors()

                try:
                    bn = b.neighbors(self.neighbors)
                except ValueError:
                    bn = b.neighbors()

                offspring.extend([a, b] + an + bn)

            population = self._tournament_select(
                population + offspring,
                self.sample_size,
            )

            candidate = max(population, key=lambda solution: solution.score)

            if best.score < candidate.score:
                best = candidate
                iterations_without_improvement = 0

            scores.append(candidate.score)

        return best, scores

    def _roulette_select(self, population: list[Solution]):
        minimum = min(solution.score for solution in population)
        scores = [solution.score - minimum + 1 for solution in population]
        total = sum(scores)
        probabilities = [score / total for score in scores]
        return [
            self._choose(population, probabilities)
            for _ in range(self.population_size)
        ]

    def _tournament_select(self, population: list[Solution], k: int):
        result: list[Solution] = []

        for _ in range(self.population_size):
            choices = random.sample(population, k)
            result.append(max(choices, key=lambda solution: solution.score))

        return result

    def _choose(self, population: list[Solution], scores: list[float]):
        target = random.random()
        total = 0

        for i, score in enumerate(scores):
            if total + score >= target:
                return population[i]
            total += score

        # This should not be reached, but perhaps it will, due to floating point
        # imprecisions.
        raise ValueError("Sum of all scores is less than the target value.")


if __name__ == "__main__":
    from pathlib import Path

    from core.statistics import Analyzer

    path = Path("instances/f.txt")

    instance = SlideshowProblem.load_instance(path)
    statistics = Analyzer.analyze(instance, Genetic, {})

    print(f"Time: {statistics.time:.2f} s\nScore: {statistics.solution.score}")
