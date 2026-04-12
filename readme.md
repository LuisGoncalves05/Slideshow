# Slideshow Problem

An implementation of the [Slideshow Problem](https://www.kaggle.com/competitions/hashcode-photo-slideshow) and several optimization algorithms for the 2026 IA@FEUP course.

## Problem Description

A set of vertical and horizontal photos is provided, each with one or more associated tags. The problem is to find the slideshow with the most interesting transitions between slides. Slides can be composed of a horizontal or two vertical photos. The interest of a transition between slides is the minimum of:

- the number of common tags
- the number of tags in the first slide and not in the second
- the number of tags in the second slide and not in the first

The similarity of two vertical photos on a single slide is not taken into account.

## Implemented Algorithms and their Parameters

We implemented four different algorithms. The **Brute-Force** algorithm tries all the possible permutations and produces optimal results. It is used to check if the remaining algorithms are correct, since its implementation is very simple as likely has no errors.

**Hill-Climbing with Steepest Ascent** is an algorithm that considers all the neighbors of the current state and chooses the one with the higher score to move to. If no neighbor improves the current score, the algorithm terminates. For large instances of this problem ($> 100$ photos), we perform sampling, i.e., steepest ascent is performed only within a random sample of the neighbors. Additionally, random restarts are performed: the algorithm is repeated several times from different initial states to prevent it from being caught in the first local minimum.

- The `Neighbors` parameter controls how many neighbors are generated in random sampling.
- The `Restarts` parameter controls how many random restarts are used.

**Simulated Annealing** also starts from a random initial state. It considers a single neighbor at a time and switches to it if its score is better. To prevent getting stuck at local minima, though, it also accepts worse neighbors with a given probability. This probability decreases over time, as it gets closer to the global maximum.

- The `Temperature` parameter controls the initial probability of accepting a worse solution.
- The `Cooling` parameter controls how much the temperature decreases over time. The temperature is multiplied by this parameter at every iteration.
- The algorithm stops once its temperature is below the `Tolerance`.

The **Genetic Algorithm** keeps a pool of solutions (the population) which are paired to generate offspring. These offspring are then selected using tournament selection to form the next generation (roulette selection has also been attempted, but its results were not as good). 

- The `Population` parameter controls the size of the population.
- The `Sample` parameter controls the sample size for tournament selection.
- The `Mutation` parameter controls the mutation rate of offspring.
- The `Plateau` parameter controls the number of iterations without improvement until the algorithms starts.

## Navigating the Code

The slideshow problem logic and the various algorithms are implemented under `core/`. For the GUI, we use an HTML+JS+CSS frontend and Python backend. The backend is under `backend/`, while the frontend is in `frontend/`.

## Running



Two scripts are provided, `install.sh` and `run.sh`, which create the project's virtual environment, install dependencies and expose the project interface at [localhost:8000](http://localhost:8000/).

```console
./install.sh
./run.sh
```
