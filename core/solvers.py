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
            if photo.id in used:
                continue

            used.add(photo.id)
            for slideshow in self.generate(used):
                result.append([photo.id] + slideshow)
            used.remove(photo.id)

        # Slideshows that start with two horizontal photos
        for photo_a in self.instance.vertical:
            if photo_a.id in used:
                continue

            for photo_b in self.instance.vertical:
                if photo_b.id in used or photo_b.id == photo_a.id:
                    continue

                used.add(photo_a.id)
                used.add(photo_b.id)
                for slideshow in self.generate(used):
                    result.append([photo_a.id, photo_b.id] + slideshow)
                used.remove(photo_a.id)
                used.remove(photo_b.id)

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
    from core.problem import Photo, Orientation

    instance = Instance(
        [
            Photo(1, Orientation("H"), set(["cat", "beach", "sun"])),
            Photo(2, Orientation("V"), set(["selfie", "smile"])),
            Photo(3, Orientation("V"), set(["garden", "selfie"])),
            Photo(4, Orientation("H"), set(["garden", "cat"])),
        ]
    )

    solver = HillClimbing(instance)
    problem = SlideshowProblem(instance)

    initial = problem.initial()
    print(instance.to_dict())

    print("\n".join([str(i) for i in problem.neighbors(initial)]))
