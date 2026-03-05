from abc import ABC, abstractmethod
from problem import Instance, Solution

class Solver(ABC):
    """
    Represents a strategy for solving a problem.
    """

    @abstractmethod
    def __init__(self, instance: Instance):
        pass

    @abstractmethod
    def tick(self) -> Solution:
        """
        Executes an iteration of the strategy and returns the current solution.
        """
        pass

    @abstractmethod
    def solved(self) -> bool:
        """
        Checks whether the strategy has finished.
        """
        pass

    def solve(self) -> Solution:
        """
        Executes iterations of the strategy until the final solution is reached.
        """
        solution = self.tick()
        while not self.solved(): solution = self.tick()

        return solution

    def iterations(self, n: int) -> Solution:
        """
        Executes a fixed number of iterations (stopping earlier if the final
        solution is reached).
        """
        solution = self.tick()
        for _ in range(n - 1):
            if self.solved(): break
            solution = self.tick()

        return solution
