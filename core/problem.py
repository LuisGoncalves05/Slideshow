from __future__ import annotations
import math
from pathlib import Path
from enum import Enum
from dataclasses import asdict, dataclass
from pprint import pformat
import random
from typing import Any
from abc import ABC, abstractmethod

random.seed(42)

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

            vcount = sum(1 for photo in photos if photo.orientation == Orientation.VERTICAL)
            if vcount % 2 != 0: raise ValueError(
                "Instance of the problem must have an even number of vertical photos."
            )
            return Instance(photos)

    def save(self, instance: Instance, path: Path, solution: Solution) -> None:
        result = str()

        for slide in solution.slideshow:
            if isinstance(slide, HorizonontalSlide): result += f'{slide.photo.id}\n'
            else:
                assert isinstance(slide, VerticalSlide)
                result += f'{slide.left.id} {slide.right.id}\n'


        with open(path, "w") as f:
            f.write(f"{len(solution.slideshow)}\n{result}")

class Orientation(Enum):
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
        return pformat(self)

    def json(self):
        data = asdict(self)
        data["orientation"] = self.orientation.value
        data["tags"] = list(self.tags)
        return data

class Slide(ABC):
    """
    Represents a slide in the slideshow problem
    """

    @abstractmethod
    def tags(self) -> set[str]:
        pass

    @abstractmethod
    def json(self) -> Any:
        pass

    @abstractmethod
    def __str__(self) -> str:
        pass

@dataclass
class HorizonontalSlide(Slide):
    """
    Represents a slide with a single horizontal photo in the slideshow problem
    """

    photo: Photo

    def tags(self):
        return self.photo.tags

    def json(self):
        return {
            'type': Orientation.HORIZONTAL.value,
            'photo': self.photo.json()
        }

    def __str__(self):
        return str(self.photo.id)

@dataclass
class VerticalSlide(Slide):
    """
    Represents a slide with two vertical photos in the slideshow problem
    """

    left: Photo
    right: Photo

    def tags(self):
        return self.left.tags.union(self.right.tags)

    def json(self):
        return {
            'type': Orientation.VERTICAL.value,
            'left': self.left.json(),
            'right': self.right.json()
        }

    def __str__(self) -> str:
        return f'{self.left.id} {self.right.id}'


class Solution:
    """
    Represents a solution to an instance of an optimization problem.
    """

    def __init__(self, slideshow: list[Slide], score: int | None = None):
        self.slideshow = slideshow

        # Although not strictly needed, this prevents iteration of the complete
        # array of slides every time a vertical swap is performed.
        self.vertical_indices = [i for i, slide in enumerate(slideshow) if isinstance(slide, VerticalSlide)]

        # The result of get_score is also cached to prevent further calculaitns
        if score is None: self.score = self.complete_score()
        else: self.score = score

    def complete_score(self):
        """
        Evaluates a given slideshow solution for a given instance, returning a score.
        """

        result = 0

        tags = [slide.tags() for slide in self.slideshow]
        for a, b in zip(tags, tags[1:]):
            result += min(
                len(a & b),
                len(a - b),
                len(b - a)
            )

        return result

    def score_slide(self, slides: list[Slide], index: int):
        """
        Scores the transitions associated with a slide
        """
        result = 0

        if index > 0:
            a = slides[index - 1].tags()
            b = slides[index].tags()
            result += min(
                len(a & b),
                len(a - b),
                len(b - a)
            )

        if index < len(slides) - 1:
            a = slides[index].tags()
            b = slides[index + 1].tags()
            result += min(
                len(a & b),
                len(a - b),
                len(b - a)
            )

        return result

    def neighbor(self):
        """
        Creates a random mutation of the original solution
        """

        # The choice between vertical photo swapping and slide swapping is done
        # at random

        if random.random() > 0.5: return self.swap_slides()
        return self.swap_vertical()

    def swap_slides(self):
        """
        Creates a mutation of the original solution by swapping two random slides
        """
        result = self.slideshow.copy()

        a = math.floor(random.random() * len(result))
        b = math.floor(random.random() * len(result))
        result[a], result[b] = result[b], result[a]

        score = self.score - self.score_slide(self.slideshow, a) - self.score_slide(self.slideshow, b) + self.score_slide(result, a) + self.score_slide(result, b)

        return Solution(result, score)

    def swap_vertical(self):
        """
        Creates a mutation of the original solution by swapping two vertical slides
        """
        result = self.slideshow.copy()

        a = math.floor(random.random() * len(self.vertical_indices))
        b = math.floor(random.random() * len(self.vertical_indices))
        left = self.slideshow[self.vertical_indices[a]]
        right = self.slideshow[self.vertical_indices[b]]

        assert isinstance(left, VerticalSlide) and isinstance(right, VerticalSlide)

        result[self.vertical_indices[a]] = VerticalSlide(left.left, right.right)
        result[self.vertical_indices[b]] = VerticalSlide(right.left, left.right)

        return Solution(result)

    def crossover(self, other: Solution):
        a = random.randint(0, len(self.slideshow))
        b = random.randint(0, len(self.slideshow))
        if b < a: a, b = b, a

        first = self.slideshow[0:a] + [None] * (b - a) + self.slideshow[b:]
        second = [None] * a + self.slideshow[a:b] + [None] * (len(self.slideshow) - b)

        first_elements: set[int] = set()
        for slide in first:
            if isinstance(slide, HorizonontalSlide):
                first_elements.add(slide.photo.id)
            elif isinstance(slide, VerticalSlide):
                first_elements.add(slide.left.id)
                first_elements.add(slide.right.id)

        second_elements: set[int] = set()
        for slide in second:
            if isinstance(slide, HorizonontalSlide):
                second_elements.add(slide.photo.id)
            elif isinstance(slide, VerticalSlide):
                second_elements.add(slide.left.id)
                second_elements.add(slide.right.id)

        i = a # pointer to position in first array
        j = 0 # pointer to position in the slideshow
        waiting: Photo | None = None
        while i < b and j < len(other.slideshow):
            slide = other.slideshow[j]
            j += 1

            if isinstance(slide, HorizonontalSlide):
                if slide.photo.id in first_elements: continue
                first[i] = slide
                i += 1

            if isinstance(slide, VerticalSlide):
                if slide.left.id in first_elements and slide.right.id in first_elements: continue

                if slide.left.id not in first_elements and slide.right.id not in first_elements:
                    first[i] = slide
                    i += 1
                else:
                    if slide.left.id in first_elements:  considering = slide.right
                    else: considering = slide.left
                    if waiting is None:
                        waiting = considering
                    else:
                        first[i] = VerticalSlide(waiting, considering)
                        i += 1
                        waiting = None

        i = 0 if a != 0 else b # pointer to position in second array
        j = 0 # pointer to position in the slideshow
        waiting = None
        while i < len(first) and j < len(self.slideshow):
            slide = self.slideshow[j]
            j += 1

            if isinstance(slide, HorizonontalSlide):
                if slide.photo.id in second_elements: continue
                second[i] = slide
                i += 1

            if isinstance(slide, VerticalSlide):
                if slide.left.id in second_elements and slide.right.id in second_elements: continue

                if slide.left.id not in second_elements and slide.right.id not in second_elements:
                    second[i] = slide
                    i += 1
                else:
                    if slide.left.id in second_elements: considering = slide.right
                    else: considering = slide.left
                    if waiting is None:
                        waiting = considering
                    else:
                        second[i] = VerticalSlide(waiting, considering)
                        i += 1
                        waiting = None

            if i == a: i = b

        return Solution(first), Solution(second)

    @staticmethod
    def random(instance: Instance):
        """
        Generates a random solution for a given set of photos
        """

        horizontal = [photo for photo in instance.photos if photo.orientation == Orientation.HORIZONTAL]
        vertical = [photo for photo in instance.photos if photo.orientation == Orientation.VERTICAL]

        random.shuffle(vertical)
        horizontal_slides = [HorizonontalSlide(photo) for photo in horizontal]
        vertical_slides = [VerticalSlide(a, b) for a, b in zip(vertical[::2], vertical[1::2])]

        slideshow: list[Slide] = list(horizontal_slides + vertical_slides)
        random.shuffle(slideshow)
        return Solution(slideshow)

    def json(self):
        return {
            'score': self.score,
            'slides': [slide.json() for slide in self.slideshow]
        }

    def __str__(self):
        return str(self.slideshow)


@dataclass
class Instance:
    """
    Represents an instance of the slideshow problem.
    """

    photos: list[Photo]

    def json(self):
        return [photo.json() for photo in self.photos]

    def __str__(self):
        return pformat(self)
