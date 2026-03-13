from abc import ABC, abstractmethod
from collections.abc import Iterator
from core.problem import SlideshowProblem, Instance, Solution

class Solver(ABC):
    """
    Represents a strategy for solving a problem.
    """

    def __init__(self, instance: Instance):
        self.instance = instance

    @abstractmethod
    def solve(self) -> Iterator[Solution]:
        """
        Executes the strategy and returns an iterator of solutions.
        """
        pass

    @abstractmethod
    def best(self) -> Solution:
        """
        Executes the strategy and returns the best solution found.
        """
        pass


class BruteForce(Solver):
    """
    Brute-force approach to the slideshow problem
    """

    def solve(self):
        for order in self.generate(set()):
            yield Solution(order)

    def best(self):
        best_solution = None
        best_score = 0

        for solution in self.solve():
            score = SlideshowProblem.score(self.instance, solution)
            if score > best_score:
                best_score = score
                best_solution = solution

        assert best_solution is not None
        return best_solution

    def generate(self, used: set[int]) -> list[list[int]]:
        """
        Create all possible slideshows, ensuring that vertical photos are
        paired together.
        """

        # If all photos were used, the only possible slideshow is the empty one
        if len(used) == len(self.instance.photos): return [[]]

        result: list[list[int]] = []

        # Slideshows that start with a horizontal photo
        for photo in self.instance.horizontal:
            if photo.id in used: continue

            used.add(photo.id)
            for slideshow in self.generate(used):
                result.append([photo.id] + slideshow)
            used.remove(photo.id)

        # Slideshows that start with two horizontal photos
        for photo_a in self.instance.vertical:
            if photo_a.id in used: continue

            for photo_b in self.instance.vertical:
                if photo_b.id in used or photo_b.id == photo_a.id: continue

                used.add(photo_a.id)
                used.add(photo_b.id)
                for slideshow in self.generate(used):
                    result.append([photo_a.id, photo_b.id] + slideshow)
                used.remove(photo_a.id)
                used.remove(photo_b.id)

        return result


class HillClimbing(Solver):
    """
    Hill-climbing approach to the slideshow problem
    """

    def solve(self):
        yield(Solution([]))

    def best(self):
        return Solution([])


class SimulatedAnnealing(Solver):
    """
    Simulated annealing approach to the slideshow problem
    """

    def solve(self):
        yield (Solution([]))

    def best(self):
        return Solution([])


class Genetic(Solver):
    """
    Genetic algorithm approach to the slideshow problem
    """

    def solve(self):
        yield (Solution([]))

    def best(self):
        return Solution([])
