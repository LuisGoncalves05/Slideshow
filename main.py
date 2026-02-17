from __future__ import annotations
from abc import ABC, abstractmethod
from pathlib import Path

class Problem:
    """
    Represents an optimization problem.
    """

    @staticmethod
    def score(instance: Instance, solution: Solution) -> float:
        """
        Evaluates a given solution
        """
        raise NotImplementedError

    @staticmethod
    def load(path: Path) -> Instance:
        """
        Loads an instance of the problem from a file
        """
        raise NotImplementedError

    @staticmethod
    def save(path: Path, solution: Solution) -> None:
        """
        Saves a solution for an instance of a problem to a file.
        """
        raise NotImplementedError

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

class Instance:
    """
    Represents an instance of an optimization problem.
    """
    pass

class Solution:
    """
    Represents a solution to an instance of an optimization problem.
    """
    pass
