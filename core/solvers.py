from abc import ABC, abstractmethod
from core.problem import SlideshowProblem, Instance, Solution


class Solver(ABC):
    """
    Represents a strategy for solving a problem.
    """

    _registry: dict[str, type["Solver"]] = {}

    def __init__(self, instance: Instance):
        self.instance = instance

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

    @abstractmethod
    def solve(self) -> tuple[Solution, list[Solution]]:
        """
        Executes the strategy and returns the best solution and the list of solutions that lead to it.
        """
        pass


class BruteForce(Solver):
    """
    Brute-force approach to the slideshow problem
    """

    def solve(self):
        solutions = [
            Solution(SlideshowProblem(self.instance).score(order), order)
            for order in self.generate()
        ]
        best_solution = max(solutions)

        return best_solution, solutions

    def generate(self, used: set[int] = set()) -> list[list[int]]:
        """
        Create all possible slideshows, ensuring that vertical photos are
        paired together.
        """

        # If all photos were used, the only possible slideshow is the empty one
        if len(used) == len(self.instance.photos):
            return [[]]

        result: list[list[int]] = []

        # Slideshows that start with a horizontal photo
        for photo in self.instance.horizontal:
            if photo in used:
                continue

            used.add(photo)
            for slideshow in self.generate(used):
                result.append([photo] + slideshow)
            used.remove(photo)

        # Slideshows that start with two horizontal photos
        for photo_a in self.instance.vertical:
            if photo_a in used:
                continue

            for photo_b in self.instance.vertical:
                if photo_b in used or photo_b == photo_a:
                    continue

                used.add(photo_a)
                used.add(photo_b)
                for slideshow in self.generate(used):
                    result.append([photo_a, photo_b] + slideshow)
                used.remove(photo_a)
                used.remove(photo_b)

        return result


class HillClimbing(Solver):
    """
    Hill-climbing approach to the slideshow problem.
    """

    def solve(self):
        problem = SlideshowProblem(self.instance)
        best_solution = problem.initial()
        solutions = [best_solution]

        while True:
            best_neighbor = max(problem.neighbors(best_solution))
            if best_neighbor <= best_solution:
                break

            best_solution = best_neighbor
            solutions.append(best_solution)
            print(best_solution.score)

        return best_solution, solutions


class SimulatedAnnealing(Solver):
    """
    Simulated annealing approach to the slideshow problem.
    """

    def solve(self):
        return Solution(0, []), [Solution(0, [])]


class Genetic(Solver):
    """
    Genetic algorithm approach to the slideshow problem.
    """

    def solve(self):
        return Solution(0, []), [Solution(0, [])]


if __name__ == "__main__":
    from pathlib import Path
    path = Path(f"instances/f.txt")

    instance = SlideshowProblem.from_path(path).instance

    solver = HillClimbing(instance)
    problem = SlideshowProblem(instance)

    initial = problem.initial()
    s, ls = solver.solve()
    print(s)
