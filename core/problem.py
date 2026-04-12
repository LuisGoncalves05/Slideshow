from __future__ import annotations

import random
from abc import ABC, abstractmethod
from dataclasses import asdict, dataclass
from enum import Enum
from pathlib import Path
from pprint import pformat
from typing import Any, Optional, cast

# A seed is used to ensure that stochastic algorithm results are reproducible.
random.seed(42)


class SlideshowProblem:
    """
    Represents a photo slideshow optimization problem.
    """

    @staticmethod
    def load_instance(path: Path):
        """
        Loads an instance of the problem from a file.
        """

        with open(path, "r") as f:
            n = int(f.readline().strip())
            photos: list[Photo] = list()
            for i in range(n):
                line = f.readline().strip().split()
                orientation = Orientation(line[0])
                tags = set(line[2:])
                photos.append(Photo(i, orientation, tags))

            vcount = sum(
                1
                for photo in photos
                if photo.orientation == Orientation.VERTICAL
            )
            if vcount % 2 != 0:
                raise ValueError(
                    "Instance of the problem must have an even number of vertical photos."
                )

            return Instance(photos)


class Orientation(Enum):
    """
    Represents a photo's orientation.
    """

    HORIZONTAL = "H"
    VERTICAL = "V"


@dataclass
class Photo:
    """
    Represents a photo in the slideshow problem.
    """

    id: int
    orientation: Orientation
    tags: set[str]

    def __str__(self):
        """
        Returns the string representation of a photo.
        """

        return pformat(self)

    def json(self):
        """
        Returns the json representation of a photo.
        """

        data = asdict(self)
        data["orientation"] = self.orientation.value
        data["tags"] = list(self.tags)

        return data


class Slide(ABC):
    """
    Represents a slide in the slideshow problem.
    """

    @abstractmethod
    def tags(self) -> set[str]:
        """
        Returns the tags associated with a slide.
        """

        pass

    @abstractmethod
    def json(self) -> dict[str, Any]:
        """
        Returns the json representation of a slide.
        """

        pass

    @abstractmethod
    def __str__(self) -> str:
        """
        Returns the string representation of a slide.
        """

        pass


@dataclass
class HorizontalSlide(Slide):
    """
    Represents a slide with a single horizontal photo in the slideshow problem.
    """

    photo: Photo

    def tags(self):
        return self.photo.tags

    def json(self) -> dict[str, Any]:
        return {
            "type": Orientation.HORIZONTAL.value,
            "photo": self.photo.json(),
        }

    def __str__(self):
        return f"{self.photo.id}"


@dataclass
class VerticalSlide(Slide):
    """
    Represents a slide with two vertical photos in the slideshow problem.
    """

    left: Photo
    right: Photo

    def __post_init__(self):
        # Improves performance.
        # Can't change left or right components without recalculating.
        self._tags = self.left.tags | self.right.tags

    def tags(self):
        return self._tags

    def json(self) -> dict[str, Any]:
        return {
            "type": Orientation.VERTICAL.value,
            "left": self.left.json(),
            "right": self.right.json(),
        }

    def __str__(self):
        return f"{self.left.id} {self.right.id}"


class Solution:
    """
    Represents a solution to an instance of an optimization problem.
    """

    def __init__(self, slideshow: list[Slide], score: Optional[int] = None):
        self.slideshow = slideshow

        # Although not strictly needed, this prevents iteration of the complete
        # array of slides every time a vertical swap is performed.
        self.vertical_indices = [
            i
            for i, slide in enumerate(slideshow)
            if isinstance(slide, VerticalSlide)
        ]

        # The result of get_score is also cached to prevent further
        # calculations.
        if score is None:
            self.score = self._score()
        else:
            self.score = score

    @staticmethod
    def _score_left(slideshow: list[Slide], index: int) -> int:
        """
        Scores the transition from slideshow[index - 1] to slideshow[index].
        Returns 0 if there is no left neighbor.
        """

        if index == 0:
            return 0

        a = slideshow[index - 1].tags()
        b = slideshow[index].tags()

        return min(
            len(a & b),
            len(a - b),
            len(b - a),
        )

    @staticmethod
    def _score_right(slideshow: list[Slide], index: int) -> int:
        """
        Scores the transition from slideshow[index] to slideshow[index + 1].
        Returns 0 if there is no right neighbor.
        """

        if index >= len(slideshow) - 1:
            return 0

        a = slideshow[index].tags()
        b = slideshow[index + 1].tags()

        return min(
            len(a & b),
            len(a - b),
            len(b - a),
        )

    @staticmethod
    def _score_segment(slideshow: list[Slide], start: int, end: int):
        """
        Compute score for the new segment [start:end].
        """

        ls = len(slideshow) - 1
        # When out of bounds return 0 as a safety net.
        if start < 0 or end < 0 or start > ls or end > ls:
            return 0

        delta = 0
        for i in range(start, end + 1):
            delta += Solution._score_left(slideshow, i)

        delta += Solution._score_right(slideshow, end)

        return delta

    @staticmethod
    def _score_slide(slideshow: list[Slide], index: int):
        """
        Scores the transitions associated with a slide.
        """

        return Solution._score_segment(slideshow, index, index)

    def _score(self):
        """
        Evaluates a given slideshow solution for a given instance, returning a
        score.
        """

        return Solution._score_segment(
            self.slideshow, 0, len(self.slideshow) - 1
        )

    def neighbors(self, n: Optional[int] = None) -> list[Solution]:
        """
        Creates n random neighbors of the original solution or all neighbors if
        n is None.
        """

        if n is None:
            return self.swap_all_slides() + self.swap_all_vertical()

        both, vertical = len(self.slideshow), len(self.vertical_indices)
        total = both + vertical

        # To ensure a fair distribution of the use of the two neighbor
        # functions, we calculate the amount of slides that can be swapped using
        # swap slide and swap vertical and pick the number of neighbors
        # according to each proportion. If there is only one neighbor, though,
        # we randomly generate slide or vertical swaps.

        if n == 1:
            if random.random() < both / total:
                return self.swap_n_slides(1)
            else:
                return self.swap_n_vertical(1)

        part = int(both / total * n)
        return self.swap_n_slides(part) + self.swap_n_vertical(n - part)

    def _generate_pairs(self, n: int, r: int) -> set[tuple[int, int]]:
        """
        Generates n random unique unordered pairs of indices from a range of r
        elements. E.g. (0, 1) is treated as being equal to (1, 0).
        """

        # Validate that n is within the number of possible unique unordered
        # pairs and is at least 1.
        if n < 1 or n > ((r - 1) * r) / 2:
            return set()

        pairs: set[tuple[int, int]] = set()

        while len(pairs) < n:
            a = random.randrange(r)
            b = random.randrange(r)
            if a != b:
                if a > b:
                    a, b = b, a
                pairs.add((a, b))

        return pairs

    def _swap_slides(self, a: int, b: int):
        """
        Returns a new solution by swapping the slides at indices a and b.
        """

        result = (
            self.slideshow[:a]
            + self.slideshow[a : b + 1][::-1]
            + self.slideshow[b + 1 :]
        )

        # Update total score by removing old contribution and adding new one.
        # Avoids full recomputation of the score per swap. Works when slides are
        # adjacent because their common transition has the same score before and
        # after the swap.
        score = (
            self.score
            - self._score_slide(self.slideshow, a)
            - self._score_slide(self.slideshow, b)
            + self._score_slide(result, a)
            + self._score_slide(result, b)
        )

        assert score == Solution(result).score

        return Solution(result, score)

    def swap_all_slides(self):
        """
        Creates all mutations of the original solution by swapping two slides.
        """

        return [
            self._swap_slides(i, j)
            for i in range(len(self.slideshow))
            for j in range(i + 1, len(self.slideshow))
        ]

    def swap_n_slides(self, n: int):
        """
        Creates n random mutations of the original solution by swapping two random
        slides.
        """

        pairs = self._generate_pairs(n, len(self.slideshow))
        return [self._swap_slides(*p) for p in pairs]

    def _swap_vertical(self, a: int, b: int):
        """
        Returns a new solution by swapping the right photo components of the
        slides at vertical indices a and b.
        """

        slideshow = self.slideshow
        result = slideshow.copy()

        # Get the slideshow indices of a and b.
        a_idx = self.vertical_indices[a]
        b_idx = self.vertical_indices[b]

        slide_a = slideshow[a_idx]
        slide_b = slideshow[b_idx]

        # Both slides need to be Vertical.
        assert isinstance(slide_a, VerticalSlide)
        assert isinstance(slide_b, VerticalSlide)

        # Recombine vertical slides.
        result[a_idx] = VerticalSlide(slide_a.left, slide_b.right)
        result[b_idx] = VerticalSlide(slide_b.left, slide_a.right)

        score_fn = self._score_slide
        old = score_fn(slideshow, a_idx) + score_fn(slideshow, b_idx)
        new = score_fn(result, a_idx) + score_fn(result, b_idx)

        # If slides are adjacent, their common transition is counted twice.
        # Remove the duplicated contribution.
        if abs(a_idx - b_idx) == 1:
            old -= self._score_right(slideshow, a_idx)
            new -= self._score_right(result, a_idx)

        # Update result score by removing old contribution and adding new one.
        # Avoids full recomputation of the score per swap.
        score = self.score - old + new

        assert score == Solution(result).score

        return Solution(result, score)

    def swap_all_vertical(self):
        """
        Creates all mutations of the original solution by swapping two vertical
        slides.
        """

        vertical_len = len(self.vertical_indices)
        return [
            self._swap_vertical(i, j)
            for i in range(vertical_len)
            for j in range(i + 1, vertical_len)
        ]

    def swap_n_vertical(self, n: int):
        """
        Creates n random mutations of the original solution by swapping two vertical
        slides.
        """

        pairs = self._generate_pairs(n, len(self.vertical_indices))
        return [self._swap_vertical(*p) for p in pairs]

    def crossover(self, other: Solution):
        """
        Combines two offspring solutions by swapping a random segment of slides between them.
        """
        length = len(self.slideshow)

        # The range to swap
        a = random.randrange(length + 1)
        b = random.randrange(length + 1)
        if b < a:
            a, b = b, a

        # Populate the parts of the offspring that correspond to the first
        # slideshow
        first = self.slideshow[0:a] + [None] * (b - a) + self.slideshow[b:]
        second = [None] * a + self.slideshow[a:b] + [None] * (length - b)

        # We now have to fill the None values in the offspring with the values
        # of the other slideshow. This is not easy, since a vertical slide may
        # have one photo already in the generated offspring and another that is
        # not in the offspring. If such a situation arises, we put the slide
        # that is not on the offspring on queue, waiting for another slide in a
        # similar situtation. Once there are two such slides, they may be put on
        # the slideshow together.

        # This scheme does not respect the pairings of vertical slides in the
        # other slideshow. It may lead to some structure loss and therefore
        # explain the bad performance that we observed when using genetic
        # algorithms. However, to the best of our knowledge, there is no way of
        # doing this crossover while respecting the pairings of vertical slides.

        # Get all the photos in the first slideshow
        first_elements: set[int] = set()
        for slide in first:
            if isinstance(slide, HorizontalSlide):
                first_elements.add(slide.photo.id)
            elif isinstance(slide, VerticalSlide):
                first_elements.add(slide.left.id)
                first_elements.add(slide.right.id)

        # Get all the photos in the second slideshow
        second_elements: set[int] = set()
        for slide in second:
            if isinstance(slide, HorizontalSlide):
                second_elements.add(slide.photo.id)
            elif isinstance(slide, VerticalSlide):
                second_elements.add(slide.left.id)
                second_elements.add(slide.right.id)

        # While there are still None values, populate the first offpsring with
        # the slides of the other slideshow

        i = a  # Pointer to position in first array.
        j = 0  # Pointer to position in the slideshow.
        waiting: Optional[Photo] = None
        while i < b and j < length:
            slide = other.slideshow[j]
            j += 1

            if isinstance(slide, HorizontalSlide):
                if slide.photo.id in first_elements:
                    continue
                first[i] = slide
                i += 1

            elif isinstance(slide, VerticalSlide):
                if (
                    slide.left.id in first_elements
                    and slide.right.id in first_elements
                ):
                    continue

                if (
                    slide.left.id not in first_elements
                    and slide.right.id not in first_elements
                ):
                    first[i] = slide
                    i += 1
                else:
                    if slide.left.id in first_elements:
                        considering = slide.right
                    else:
                        considering = slide.left
                    if waiting is None:
                        waiting = considering
                    else:
                        first[i] = VerticalSlide(waiting, considering)
                        i += 1
                        waiting = None

        # While there are still None values, populate the first offpsring with
        # the slides of the other slideshow

        i = 0 if a != 0 else b  # Pointer to position in second array.
        j = 0  # Pointer to position in the slideshow.
        waiting = None
        while i < length and j < length:
            slide = other.slideshow[j]
            j += 1

            if isinstance(slide, HorizontalSlide):
                if slide.photo.id in second_elements:
                    continue
                second[i] = slide
                i += 1

            if isinstance(slide, VerticalSlide):
                if (
                    slide.left.id in second_elements
                    and slide.right.id in second_elements
                ):
                    continue

                if (
                    slide.left.id not in second_elements
                    and slide.right.id not in second_elements
                ):
                    second[i] = slide
                    i += 1
                else:
                    if slide.left.id in second_elements:
                        considering = slide.right
                    else:
                        considering = slide.left
                    if waiting is None:
                        waiting = considering
                    else:
                        second[i] = VerticalSlide(waiting, considering)
                        i += 1
                        waiting = None

            if i == a:
                i = b

        # These asserts are used to check that the offspring are valid. They do
        # not run in production.
        assert all(x is not None for x in first)
        assert all(x is not None for x in second)
        first = cast(list[Slide], first)
        second = cast(list[Slide], second)

        # We derive the new score from the old score, to avoid full
        # recomputation of the score per crossover.

        first_score = (
            self.score
            - Solution._score_segment(self.slideshow, a, b - 1)
            + Solution._score_segment(first, a, b - 1)
        )

        second_score = (
            other.score
            if a == b
            else (
                self.score
                - Solution._score_segment(self.slideshow, 0, a - 1)
                - Solution._score_segment(self.slideshow, b, length - 1)
                + Solution._score_segment(second, 0, a - 1)
                + Solution._score_segment(second, b, length - 1)
            )
        )

        # Once again, these asserts do not run in production
        assert first_score == Solution(first).score
        assert second_score == Solution(second).score

        return Solution(first, first_score), Solution(second, second_score)

    @staticmethod
    def random(instance: Instance):
        """
        Generates a random solution for a given set of photos.
        """

        horizontal = [
            photo
            for photo in instance.photos
            if photo.orientation == Orientation.HORIZONTAL
        ]
        vertical = [
            photo
            for photo in instance.photos
            if photo.orientation == Orientation.VERTICAL
        ]

        horizontal_slides = [HorizontalSlide(photo) for photo in horizontal]

        random.shuffle(vertical)
        # Pair consecutive vertical photos after shuffling.
        vertical_pairs = zip(vertical[::2], vertical[1::2])
        vertical_slides = [VerticalSlide(*p) for p in vertical_pairs]

        slideshow: list[Slide] = list(horizontal_slides + vertical_slides)
        # Shuffle vertical and horizontal slides.
        random.shuffle(slideshow)

        return Solution(slideshow)

    def json(self) -> dict[str, Any]:
        """
        Returns the json representation of a solution.
        """

        return {
            "score": self.score,
            "slideshow": [slide.json() for slide in self.slideshow],
        }

    def __str__(self):
        """
        Returns the string representation of a solution.
        """

        return str(self.slideshow)


@dataclass
class Instance:
    """
    Represents an instance of the slideshow problem.
    """

    photos: list[Photo]

    def __str__(self):
        """
        Returns the string representation of an instance.
        """

        return pformat(self)

    def json(self):
        """
        Returns the json representation of an instance.
        """

        return [photo.json() for photo in self.photos]
