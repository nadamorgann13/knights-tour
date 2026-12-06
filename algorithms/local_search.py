import random

from genetic_algorithm import calculate_fitness, validate_chromosome


def _is_valid_chromosome(chromosome, n):
    """
    Validate a chromosome while preserving its own start position.
    """

    if not isinstance(chromosome, list):
        return False

    if not chromosome:
        return False

    if not isinstance(n, int) or isinstance(n, bool) or n < 1:
        return False

    if len(chromosome) != n * n:
        return False

    try:
        return validate_chromosome(
            chromosome,
            n,
            start_position=chromosome[0]
        )
    except (TypeError, ValueError, IndexError):
        return False


def generate_neighbors(chromosome):
    """
    Generate random neighboring chromosomes using
    Swap and Inversion operations.

    The first position (starting square) remains fixed.
    Every neighbor keeps the same positions without duplicates.

    A maximum of 50 unique neighbors is generated
    to control computational cost.
    """

    if not isinstance(chromosome, list) or len(chromosome) < 3:
        return []

    if len(set(chromosome)) != len(chromosome):
        raise ValueError("Chromosome contains duplicate positions.")

    neighbors = []
    seen = set()

    max_neighbors = min(
        50,
        len(chromosome) * (len(chromosome) - 1)
    )

    attempts = 0
    max_attempts = max_neighbors * 10

    while len(neighbors) < max_neighbors and attempts < max_attempts:

        attempts += 1
        neighbor = chromosome.copy()

        if random.random() < 0.5:
            # Swap Mutation
            i, j = random.sample(
                range(1, len(neighbor)),
                2
            )

            neighbor[i], neighbor[j] = (
                neighbor[j],
                neighbor[i]
            )

        else:
            # Inversion Mutation
            i, j = sorted(
                random.sample(
                    range(1, len(neighbor)),
                    2
                )
            )

            neighbor[i:j + 1] = reversed(
                neighbor[i:j + 1]
            )

        neighbor_key = tuple(neighbor)

        if neighbor_key not in seen and neighbor != chromosome:
            seen.add(neighbor_key)
            neighbors.append(neighbor)

    return neighbors


def evaluate_neighbor(chromosome, n):
    """
    Evaluate a chromosome using the same fitness function
    used by the Genetic Algorithm.
    """

    if not _is_valid_chromosome(chromosome, n):
        raise ValueError("Invalid chromosome.")

    return calculate_fitness(chromosome)


def select_best_neighbor(neighbors, n):
    """
    Select the neighbor with the highest fitness.

    Returns None if no neighbors are available.
    """

    if not neighbors:
        return None

    best_neighbor = None
    best_fitness = -1

    for neighbor in neighbors:

        fitness = evaluate_neighbor(neighbor, n)

        if fitness > best_fitness:
            best_fitness = fitness
            best_neighbor = neighbor

    return best_neighbor.copy()


def is_improved(old_fitness, new_fitness):
    """
    Check whether the new solution has strictly better fitness.
    """

    return new_fitness > old_fitness


def _good(a, b):
    dr = abs(a[0] - b[0])
    dc = abs(a[1] - b[1])

    return (dr == 2 and dc == 1) or (dr == 1 and dc == 2)


def apply_local_search(chromosome, n, max_iterations=10):
    if not isinstance(max_iterations, int) or isinstance(max_iterations, bool) or max_iterations < 0:
        raise ValueError("Maximum iterations must be a non-negative integer.")

    if not _is_valid_chromosome(chromosome, n):
        raise ValueError("Invalid input chromosome.")

    path = chromosome.copy()
    L = len(path)
    target = n * n - 1
    fitness = calculate_fitness(path)

    for _ in range(max_iterations):
        if fitness == target:
            break

        best_gain = 0
        best_move = None

        for i in range(1, L):
            left_old = _good(path[i - 1], path[i])

            for j in range(i + 1, L):
                if j < L - 1:
                    old = left_old + _good(path[j], path[j + 1])
                    new = _good(path[i - 1], path[j]) + _good(path[i], path[j + 1])
                else:
                    old = left_old
                    new = _good(path[i - 1], path[j])

                gain = new - old

                if gain > best_gain:
                    best_gain = gain
                    best_move = (i, j)

        if best_move is None:
            break

        i, j = best_move
        path[i:j + 1] = path[i:j + 1][::-1]
        fitness += best_gain

    return path
def improve_individual(chromosome, n):
    """
    Callback function compatible with ga.py.

    Expected signature:
        local_search(chromosome, n)

    Returns an improved chromosome.
    """

    return apply_local_search(
        chromosome,
        n,
        max_iterations=10
    )
