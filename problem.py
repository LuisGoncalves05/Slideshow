from __future__ import annotations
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
