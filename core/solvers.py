from abc import ABC, abstractmethod
from core.problem import Instance, SlideshowProblem, Solution


class Solver(ABC):
    """
    Represents a strategy for solving a problem.
    """

    _registry: dict[str, type["Solver"]] = {}

    def __init__(self, instance: Instance):
        self.instance = instance

    @abstractmethod
    def solve(self) -> tuple[Solution, list[Solution]]:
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
        solutions = [
            Solution(self.instance.score(order), order, self.instance)
            for order in self.generate()
        ]
        best_solution = max(solutions)

        return best_solution, solutions

    def generate(self, used: set[int] = set()):
        """
        Create all possible slideshows, ensuring that vertical photos are
        paired together.
        """

        instance = self.instance

        # If all photos were used, the only possible slideshow is the empty one
        if len(used) == len(instance.photos):
            return [Slideshow([])]

        result: list[Slideshow] = []

        # Slideshows that start with a horizontal photo
        for photo in instance.horizontal:
            if photo in used:
                continue

            used.add(photo)
            for slideshow in self.generate(used):
                result.append(Slideshow([photo] + slideshow))
            used.remove(photo)

        # Slideshows that start with two horizontal photos
        for photo_a in instance.vertical:
            if photo_a in used:
                continue

            for photo_b in instance.vertical:
                if photo_b in used or photo_b == photo_a:
                    continue

                used.add(photo_a)
                used.add(photo_b)
                for slideshow in self.generate(used):
                    result.append(Slideshow([photo_a, photo_b] + slideshow))
                used.remove(photo_a)
                used.remove(photo_b)

        return result


class HillClimbing(Solver):
    """
    Hill-climbing approach to the slideshow problem.
    """

    NEIGHBORS_GENERATED = 2

    def solve(self):
        best = Solution.random(self.instance)
        solutions = [best]

        changed = True
        while changed:
            changed = False

            neighbors = [best.neighbor() for _ in range(self.NEIGHBORS_GENERATED)]
            for neighbor in neighbors:
                if neighbor.score > best.score:
                    best = neighbor
                    changed = True

            solutions.append(best)
            print(best.score)

        return best, solutions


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

    def solve(self):
        return Solution(0, Slideshow([]), self.instance), [
            Solution(0, Slideshow([]), self.instance)
        ]


if __name__ == "__main__":
    from pathlib import Path

    path = Path("instances/e.txt")

    problem = SlideshowProblem.load_instance(path)
    solver = HillClimbing(problem)

    s, ls = solver.solve()
    print(s)
