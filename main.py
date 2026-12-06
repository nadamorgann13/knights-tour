"""
Connects the algorithm chosen in the GUI to the real backend function,
and returns ONE unified result structure for all three algorithms.

Unified result (keys always present):
    algorithm       str     e.g. "Genetic Algorithm"
    board_size      int     N
    success         bool    True only if the path is a fully valid tour
    path            list    [(row, col), ...]  ([] when not solved)
    board           list    numbered N x N board (None when not solved)
    execution_time  float   seconds
    nodes_explored  int     Backtracking only   (None otherwise)
    generations     int     GA / MA if reported (None otherwise)
    best_fitness    number  GA / MA if reported (None otherwise)

Contract for the GA / MA files (to be added by the team):
    genetic_algorithm.py  ->  solve_genetic(n)  -> dict
    memetic_algorithm.py  ->  solve_memetic(n)  -> dict
The returned dict needs at least "path" (and ideally "success",
"execution_time", "generations", "best_fitness").
"""

import importlib
import time

from common.knights_utils import path_to_board
from common.knights_utils import validate_tour


# GUI name -> (module file, function name)
ALGORITHM_BACKENDS = {
    "Backtracking": ("backtracking", "solve_backtracking"),
    "Genetic Algorithm": ("genatic_algorithm", "solve_genetic"),
    "Memetic Algorithm": ("memetic_algorithm", "solve_memetic"),
}


class AlgorithmNotAvailableError(Exception):
    """Raised when the backend file/function of an algorithm is missing."""


def get_solver(algorithm):
    """Import and return the solver function for the chosen algorithm."""

    if algorithm not in ALGORITHM_BACKENDS:
        raise ValueError(f"Unknown algorithm: {algorithm}")

    module_name, func_name = ALGORITHM_BACKENDS[algorithm]

    try:
        module = importlib.import_module(module_name)
    except ModuleNotFoundError as exc:
        if exc.name != module_name:
            raise  # a real missing dependency inside the module
        raise AlgorithmNotAvailableError(
            f"{algorithm} is not available yet: the file "
            f"'{module_name}.py' was not found in the project folder."
        ) from None

    solver = getattr(module, func_name, None)
    if not callable(solver):
        raise AlgorithmNotAvailableError(
            f"{algorithm} is not available yet: '{module_name}.py' "
            f"has no function '{func_name}(n)'."
        )

    return solver


def run_algorithm(algorithm, n):
    """Run the chosen algorithm on an N x N board and return a unified result."""

    solver = get_solver(algorithm)

    start = time.perf_counter()
    raw = solver(n)
    measured_time = time.perf_counter() - start

    if not isinstance(raw, dict):
        raise TypeError(f"{algorithm} must return a dictionary, got {type(raw).__name__}.")

    path = [tuple(p) for p in (raw.get("path") or [])]

    # Never trust "success" / fitness alone: re-check the path itself.
    is_valid = validate_tour(path, n)

    exec_time = raw.get("execution_time")
    if not isinstance(exec_time, (int, float)):
        exec_time = measured_time

    return {
        "algorithm": algorithm,
        "board_size": n,
        "success": is_valid,
        "path": path if is_valid else [],
        "board": path_to_board(path, n) if is_valid else None,
        "execution_time": float(exec_time),
        "nodes_explored": raw.get("nodes_explored"),
        "generations": raw.get("generations"),
        "best_fitness": raw.get("best_fitness"),
    }

