from __future__ import annotations
from pathlib import Path
from enum import Enum
from dataclasses import asdict, dataclass, field
from pprint import pformat
import random
from typing import Any, Generator, NewType, Optional

Slideshow = NewType("Slideshow", list[int])


class SlideshowProblem:
    """
    Represents a photo slideshow optimization problem.
    """

    @staticmethod
    def load_instance(path: Path) -> Instance:
        """
        Loads an instance of the problem from a file
        """

        with open(path, "r") as f:
            n = int(f.readline().strip())
            photos: list[Photo] = list()
            for i in range(n):
                line = f.readline().strip().split()
                orientation = Orientation(line[0])
                tags = set(line[2:])
                photos.append(Photo(i, orientation, tags))
            return Instance(photos)

    def save(self, instance: Instance, path: Path, solution: Solution) -> None:
        slideshow = solution.slideshow
        photos = instance.photos
        if len(slideshow) != len(instance.photos):
            raise ValueError(
                "The solution must contain the same amount of photos as the instance"
            )

        slides = 0
        str = ""
        i = 0
        while i < len(slideshow):
            slides += 1

            ith = slideshow[i]
            if photos[ith].orientation == Orientation.HORIZONTAL:
                str += f"{ith}\n"
                i += 1
            else:
                jth = slideshow[i + 1]
                if photos[jth].orientation != Orientation.VERTICAL:
                    raise ValueError(
                        "Vertical photos must be paired together in the slideshow"
                    )
                str += f"{ith} {jth}\n"
                i += 2

        with open(path, "w") as f:
            f.write(f"{slides}\n{str}")


@dataclass
class Instance:
    """
    Represents an instance of the slideshow problem.
    """

    photos: list[Photo]
    horizontal: set[int] = field(init=False)
    vertical: set[int] = field(init=False)

    def __post_init__(self):
        self.horizontal = set(
            photo.id
            for photo in self.photos
            if photo.orientation == Orientation.HORIZONTAL
        )

        self.vertical = set(
            photo.id
            for photo in self.photos
            if photo.orientation == Orientation.VERTICAL
        )

        if len(self.vertical) % 2 != 0:
            raise ValueError(
                "Instance of the problem must have an even number of vertical photos."
            )

    def score(self, slideshow: Slideshow):
        """
        Evaluates a given slideshow solution for a given instance, returning a score.
        """
        if len(slideshow) != len(self.photos):
            raise ValueError(
                "The solution must contain the same amount of photos as the instance"
            )

        return self.score_part(slideshow)

    def score_part(self, slideshow: Slideshow):
        """
        Evaluates a given slideshow partial solution for a given instance, returning a score.
        """
        photos = self.photos

        score = 0.0
        previous_tags: set[str] = set()

        i = 0
        while i < len(slideshow):
            ith = slideshow[i]
            if photos[ith].orientation == Orientation.HORIZONTAL:
                tags = photos[ith].tags
                i += 1
            else:
                jth = slideshow[i + 1]
                if photos[jth].orientation != Orientation.VERTICAL:
                    raise ValueError(
                        "Vertical photos must be paired together in the slideshow"
                    )
                tags = photos[ith].tags.union(photos[jth].tags)
                i += 2

            if len(previous_tags) == 0:  # first iteration
                previous_tags = tags
                continue

            common = len(previous_tags.intersection(tags))
            only1 = len(previous_tags.difference(tags))
            only2 = len(tags.difference(previous_tags))

            score += min(common, only1, only2)
            previous_tags = tags

        return score

    def initial(self) -> Solution:
        """
        Creates an initial solution (a valid random permutation of the photos) to the problem.
        """

        vertical = list(self.vertical)
        random.shuffle(vertical)

        horizontal = list(self.horizontal)
        random.shuffle(horizontal)

        vl, hl = int(len(vertical) / 2), len(horizontal)
        vertical_positions = random.sample(range(hl + vl), vl)

        photos: Slideshow = Slideshow(horizontal.copy())
        for i, position in enumerate(vertical_positions):
            photos.insert(position, vertical[i])
            photos.insert(position + 1, vertical[i + 1])

        score = self.score(photos)
        return Solution(score, photos, self)

    def to_dict(self) -> list[dict[str, int | str | list[str]]]:
        return [p.to_dict() for p in self.photos]

    def __str__(self):
        return pformat(self)


@dataclass
class Photo:
    """
    Represents a photo in the slideshow problem.
    """

    id: int
    orientation: Orientation
    tags: set[str]

    def __str__(self):
        return pformat(self)

    def to_dict(self):
        data = asdict(self)
        data["orientation"] = self.orientation.value
        data["tags"] = list(self.tags)
        return data


class Orientation(Enum):
    HORIZONTAL = "H"
    VERTICAL = "V"


@dataclass(order=True)
class Solution:
    """
    Represents a solution to an instance of an optimization problem.
    """

    score: float
    slideshow: Slideshow = field(compare=False)
    instance: Instance = field(compare=False)

    def to_dict(self):
        data = asdict(self)
        data["instance"] = self.instance.to_dict()
        return data

    def get_part(self, slideshow: Slideshow, i: int, front: bool) -> Slideshow:
        """
        Returns a part of the slideshow that is at index i.
        i can point at a horizontal photo, returning it.
        i can point at a vertical photo, to the front or back of a slide.
        """
        result = None
        if i < 0 or i >= len(slideshow):
            result = []
        elif slideshow[i] in self.instance.horizontal:
            result = [slideshow[i]]
        elif front:
            result = slideshow[i : i + 2]
        else:
            result = slideshow[i - 1 : i + 1]

        return Slideshow(result)

    def swap_horizontal_horizontal(
        self, slideshow: Slideshow, i: int
    ) -> tuple[Optional[Slideshow], float]:
        """
        Returns a slideshow with the i-1th photo (which is horizontal) swapped with the ith (which is horizontal).
        """
        prev, curr = slideshow[i - 1 : i + 1]
        instance = self.instance
        horizontal = instance.horizontal

        if prev in horizontal and curr in horizontal:
            back = self.get_part(slideshow, i - 2, False)
            front = self.get_part(slideshow, i + 1, True)
            old_score = instance.score_part(
                Slideshow(back + [prev, curr] + front)
            )
            new_score = instance.score_part(
                Slideshow(back + [curr, prev] + front)
            )

            return (
                Slideshow(slideshow[: i - 1] + [curr, prev] + slideshow[i + 1 :]),
                new_score - old_score,
            )

        return None, 0.0

    def swap_vertical_horizontal(
        self, slideshow: Slideshow, i: int
    ) -> tuple[Optional[Slideshow], float]:
        """
        Returns a slideshow with the i-1th photo (which is vertical) swapped with the ith (which is horizontal).
        """
        prev, curr = slideshow[i - 1 : i + 1]
        instance = self.instance

        if prev in instance.vertical and curr in instance.horizontal:
            prev_prev = slideshow[i - 2]
            back = self.get_part(slideshow, i - 3, False)
            front = self.get_part(slideshow, i + 1, True)
            old_score = instance.score_part(
                Slideshow(back + [prev_prev, prev, curr] + front)
            )
            new_score = instance.score_part(
                Slideshow(back + [curr, prev_prev, prev] + front)
            )

            return (
                Slideshow(
                    slideshow[: i - 2] + [curr, prev_prev, prev] + slideshow[i + 1 :]
                ),
                new_score - old_score,
            )

        return None, 0.0

    def swap_horizontal_vertical(
        self, slideshow: Slideshow, i: int
    ) -> tuple[Optional[Slideshow], float]:
        """
        Returns a slideshow with the i-1th photo (which is horizontal) swapped with the ith (which is vertical).
        """
        prev, curr = slideshow[i - 1 : i + 1]
        instance = self.instance

        if prev in instance.horizontal and curr in instance.vertical:
            next = slideshow[i + 1]
            back = self.get_part(slideshow, i - 2, False)
            front = self.get_part(slideshow, i + 2, True)
            old_score = instance.score_part(
                Slideshow(back + [prev, curr, next] + front)
            )
            new_score = instance.score_part(
                Slideshow(back + [curr, next, prev] + front)
            )

            return (
                Slideshow(slideshow[: i - 1] + [curr, next, prev] + slideshow[i + 2 :]),
                new_score - old_score,
            )

        return None, 0.0

    def neighbors(self) -> Generator[Solution, Any, None]:
        """
        Returns the neighbors of a solution.
        """

        slideshow = self.slideshow
        if (n := len(slideshow)) < 3:
            raise ValueError(f"No possible neighbors for slideshow with {n} photos.")

        swaps = (
            self.swap_horizontal_horizontal,
            self.swap_vertical_horizontal,
            self.swap_horizontal_vertical,
        )

        for i in range(1, n):
            for swap in swaps:
                neighbor, delta = swap(slideshow, i)
                if neighbor is not None:
                    yield Solution(self.score + delta, neighbor, self.instance)
