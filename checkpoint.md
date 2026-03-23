# Checkpoint Delivery

## Specification

- We are given a set of photos, both vertical and horizontal. These photos should be ordered in a slideshow in such a way that maximizes the sum of transition scores between photos, and vertical photos should be paired together.
- Each photo has a set of tags. The score of a transition is defined as the minimum of the common tags between two photos, the number of tags in the first photo, and the number of tags in the second photo. Pairs of vertical photos are considered to be a single photo, and their tags are merged.

## Related Work

## Formulation as Search Problem

## Implementation So Far

We created a general backend/frontend structure, still with some hardcoded parts. Problem instance loading and solution saving is fully implemented, as well as an abstract solver class that is extended by every strategy. This class is already implemented in a brute-force and basic hill-climbing solvers. We have also implemented statistics utilities.

> Slides should have one or two screenshots of the current interface, and code excerpts if space is available.
