from abc import ABC, abstractmethod
from core.problem import Instance, SlideshowProblem, Solution, Orientation, Slide, HorizonontalSlide, VerticalSlide, Photo
from itertools import permutations
import random


class Solver(ABC):
    """
    Represents a strategy for solving a problem.
    """

    _registry: dict[str, type["Solver"]] = {}

    def __init__(self, instance: Instance):
        self.instance = instance

    @abstractmethod
    def solve(self) -> tuple[Solution, list[int]]:
        """
        Executes the strategy and returns the best solution and the list of solutions that lead to it.
        """
        pass

    def __init_subclass__(cls, **kwargs: object):
        super().__init_subclass__(**kwargs)
        cls._registry[cls.__name__] = cls

    @classmethod
    def algorithms(cls):
        return list(cls._registry.keys())

    @classmethod
    def name(cls):
        """Return a name for this solver."""
        return cls.__name__

    @classmethod
    def get_solver(cls, name: str) -> type["Solver"]:
        """
        Returns a Solver from a name string (lowercase name of solver, no whitespace).
        """
        try:
            return cls._registry[name]
        except KeyError:
            raise ValueError(f"Solver name '{name}' is invalid.")


class BruteForce(Solver):
    """
    Brute-force approach to the slideshow problem
    """

    def solve(self):
        solutions = self.generate()
        best = max(solutions, key = lambda solution: solution.score)
        scores = [solution.score for solution in solutions]
        return best, scores

    def generate(self):
        """
        Create all possible slideshows, ensuring that vertical photos are
        paired together.
        """

        horizontal = [photo for photo in self.instance.photos if photo.orientation == Orientation.HORIZONTAL]
        vertical = [photo for photo in self.instance.photos if photo.orientation == Orientation.VERTICAL]

        result: list[Solution] = []
        for v in self.generate_pairings(vertical):
            horizontal_slides = [HorizonontalSlide(photo) for photo in horizontal]
            vertical_slides = [VerticalSlide(a, b) for a, b in zip(v[::2], v[1::2])]
            slideshow: list[Slide] = list(horizontal_slides + vertical_slides)
            for s in permutations(slideshow):
                result.append(Solution(list(s)))

        return result

    def generate_pairings(self, vertical: list[Photo]) -> list[list[Photo]]:
        if vertical == []: return [[]]

        result: list[list[Photo]] = []
        for i in range(1, len(vertical)):
            a, b = vertical[0], vertical[i]
            for rest in self.generate_pairings(vertical[1:i] + vertical[i + 1:]):
                result.append([a, b] + rest)

        return result


class HillClimbing(Solver):
    """
    Hill-climbing approach to the slideshow problem.
    """

    NEIGHBORS_GENERATED = 20

    def solve(self):
        best = Solution.random(self.instance)
        scores = [best.score]

        changed = True
        while changed:
            changed = False

            neighbors = [best.neighbor() for _ in range(self.NEIGHBORS_GENERATED)]
            for neighbor in neighbors:
                if neighbor.score > best.score:
                    best = neighbor
                    changed = True

            scores.append(best.score)

        for slide in best.slideshow:
            if isinstance(slide, HorizonontalSlide):
                print('horizontal')
                print(slide.photo.id)
            else:
                assert isinstance(slide, VerticalSlide)
                print('vertical')
                print(slide.left.id)
                print(slide.right.id)

        return best, scores


class SimulatedAnnealing(Solver):
    """
    Simulated annealing approach to the slideshow problem.
    """

    def solve(self):
        return Solution(0, Slideshow([]), self.instance), [
            Solution(0, Slideshow([]), self.instance)
        ]


class Genetic(Solver):
    """
    Genetic algorithm approach to the slideshow problem.
    """

    POPULATION_SIZE = 20
    PLATEAU_LIMIT = 50

    def solve(self):
        population = [Solution.random(self.instance) for _ in range(self.POPULATION_SIZE)]

        best = population[0]
        scores = [best.score]
        iterations_without_improvement = 0

        while iterations_without_improvement < self.PLATEAU_LIMIT:
            iterations_without_improvement += 1

            offspring: list[Solution] = []
            for i in range(0, self.POPULATION_SIZE, 2):
                a, b = population[i].crossover(population[i + 1])
                a = a.neighbor()
                b = b.neighbor()
                offspring.extend([a, b])

            population = self.roulette_select(population + offspring, self.POPULATION_SIZE)
            candidate = max(population, key = lambda solution: solution.score)

            if best.score < candidate.score:
                best = candidate
                iterations_without_improvement = 0

            scores.append(candidate.score)

        for slide in best.slideshow:
            if isinstance(slide, HorizonontalSlide):
                print('horizontal')
                print(slide.photo.id)
            else:
                assert isinstance(slide, VerticalSlide)
                print('vertical')
                print(slide.left.id)
                print(slide.right.id)

        return best, scores

    def roulette_select(self, population: list[Solution], n: int):
        total = sum(solution.score for solution in population)
        probabilities = [solution.score / total for solution in population]
        return [self.choose(population, probabilities) for _ in range(self.POPULATION_SIZE)]

    def choose(self, population: list[Solution], scores: list[float]):
        target = random.random()
        total = 0

        for i, score in enumerate(scores):
            if total + score >= target:
                return population[i]
            total += score

        # This should not be reached, but perhaps it will, due to floating point
        # imprecisions?
        raise ValueError("sum of all scores is less than the target value")


if __name__ == "__main__":
    from pathlib import Path

    path = Path("instances/e.txt")

    problem = SlideshowProblem.load_instance(path)
    solver = HillClimbing(problem)

    s, ls = solver.solve()
    print(s)
