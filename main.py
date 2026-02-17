from __future__ import annotations
from abc import ABC, abstractmethod
from pathlib import Path

class Problem:
    @staticmethod
    def score(solution: Solution) -> int:
        raise NotImplementedError

    @staticmethod
    def load(path: Path) -> Input:
        raise NotImplementedError

    @staticmethod
    def save(path: Path, solution: Solution) -> None:
        raise NotImplementedError

class Solver(ABC):
    @abstractmethod
    def __init__(self, input: Input):
        pass

    @abstractmethod
    def tick(self) -> Solution:
        pass

    @abstractmethod
    def solved(self) -> bool:
        pass

    def solve(self) -> Solution:
        solution = self.tick()
        while not self.solved(): solution = self.tick()

        return solution

    def iterations(self, n: int) -> Solution:
        solution = self.tick()
        for _ in range(n - 1):
            if self.solved(): break
            solution = self.tick()

        return solution


class Input:
    pass

class Solution:
    pass
