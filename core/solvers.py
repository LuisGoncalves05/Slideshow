from abc import ABC, abstractmethod
from core.problem import (
    Instance,
    SlideshowProblem,
    Solution,
    Orientation,
    Slide,
    HorizontalSlide,
    VerticalSlide,
)
from itertools import permutations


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

        result: list[Solution] = []
        for h in permutations(horizontal):
            for v in permutations(vertical):
                horizontal_s = [HorizontalSlide(photo) for photo in h]
                vertical_s = [VerticalSlide(*p) for p in zip(v[::2], v[1::2])]
                slideshow: list[Slide] = list(horizontal_s + vertical_s)

                result.append(Solution(slideshow))

        return result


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
            solutions.append(Solution([], 0))
            solutions.extend(trail)
            if solution.score > best.score:
                best = solution

        return best, solutions

    def solve_single(self):
        """
        Executes one run of the random restart Hill-climbing algorithm.
        """

        best = Solution.random(self.instance)
        solutions = [best]

        changed = True
        while changed:
            changed = False

            neighbors = best.neighbors(self.neighbors_generated)
            for neighbor in neighbors:
                if neighbor.score > best.score:
                    best = neighbor
                    changed = True

            solutions.append(best)

        return best, solutions


class SimulatedAnnealing(Solver):
    """
    Simulated annealing approach to the slideshow problem.
    """

    def solve(self):
        return Solution([], 0), [Solution([], 0)]


class Genetic(Solver):
    """
    Genetic algorithm approach to the slideshow problem.
    """

    def solve(self):
        return Solution([], 0), [Solution([], 0)]


if __name__ == '__main__':
    from pathlib import Path
    from core.statistics import Analyzer

    path = Path('instances/f.txt')

    instance = SlideshowProblem.load_instance(path)
    statistics = Analyzer.analyze(instance, HillClimbing)

    print(f'Time: {statistics.time:.2f} s\nScore: {statistics.solution.score}')
