from __future__ import annotations
from pathlib import Path
from enum import Enum


class SlideshowProblem:
    """
    Represents a photo slideshow optimization problem.
    """

    @staticmethod
    def score(instance: Instance, solution: Solution) -> float:
        """
        Evaluates a given slideshow solution for a given instance, returning a score.
        """
        slideshow = solution.slideshow
        photos = instance.photos
        if len(slideshow) != len(instance.photos):
            raise ValueError(
                "The solution must contain the same amount of photos as the instance"
            )

        score = 0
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

    @staticmethod
    def load(path: Path) -> Instance:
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

    @staticmethod
    def save(path: Path, instance: Instance, solution: Solution) -> None:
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


class Instance:
    """
    Represents an instance of the slideshow problem.
    """

    def __init__(self, photos: list[Photo]):
        self.photos = photos
        self.horizontal = [
            photo for photo in photos if photo.orientation == Orientation.HORIZONTAL
        ]
        self.vertical = [
            photo for photo in photos if photo.orientation == Orientation.VERTICAL
        ]

    def __str__(self):
        str = "Instance(\n\tPhotos={\n"
        for photo in self.photos:
            str += f"\t\t{photo}"
        str += "\t}\n)\n"

        return str

    def to_dict(self) -> list[dict[str, int | str | list[str]]]:
        return [
            {"id": photo.id, "orientation": photo.orientation.value, "tags": list(photo.tags)}
            for photo in self.photos
        ]


class Photo:
    """
    Represents a photo in the slideshow problem.
    """

    def __init__(self, id: int, orientation: Orientation, tags: set[str]):
        self.id = id
        self.orientation = orientation
        self.tags = tags

    def __str__(self):
        return (
            f"Photo(id={self.id}, orientation={self.orientation}, tags={self.tags})\n"
        )


class Orientation(Enum):
    HORIZONTAL = "H"
    VERTICAL = "V"


class Solution:
    """
    Represents a solution to an instance of an optimization problem.
    """

    def __init__(self, slideshow: list[int]):
        self.slideshow = slideshow

    def __str__(self):
        str = f"Solution(\n\tSlideshow={self.slideshow}\n)\n"
        return str