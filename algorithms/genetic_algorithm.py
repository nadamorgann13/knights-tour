import random
import time
from common.knights_utils import is_knight_move, validate_tour, path_to_board


# ----------------------------------------------------------------------
# Chromosome creation
# ----------------------------------------------------------------------
def create_chromosome(n, start_position=(0, 0)):
    """
    Create one Full Permutation chromosome.
    The starting position is always the first square.
    The second square is a random legal knight move,
    if a legal move is available.
    All remaining squares are shuffled randomly.
    """

    chromosome = []

    # 1. Add all board positions
    for row in range(n):
        for col in range(n):
            chromosome.append((row, col))

    # Check if the starting position exists
    if start_position not in chromosome:
        return None

    # 2. Remove the starting position
    chromosome.remove(start_position)

    # 3. Find all legal first moves
    legal_moves = []
    for square in chromosome:
        if is_knight_move(start_position, square):
            legal_moves.append(square)

    # 4. Choose one legal first move randomly
    first_move = None
    if len(legal_moves) > 0:
        first_move = random.choice(legal_moves)
        chromosome.remove(first_move)

    # 5. Shuffle the remaining positions
    random.shuffle(chromosome)

    # 6. Put the starting position at the beginning
    chromosome.insert(0, start_position)

    # 7. Put the first legal move in the second position
    if first_move is not None:
        chromosome.insert(1, first_move)

    return chromosome


def validate_chromosome(chromosome, n, start_position=(0, 0)):
    """
    Validate the structure of a Full Permutation chromosome.
    """

    if chromosome is None:
        return False

    if len(chromosome) != n * n:
        return False

    if len(chromosome) == 0 or chromosome[0] != start_position:
        return False

    if len(set(chromosome)) != len(chromosome):
        return False

    expected_positions = set()
    for row in range(n):
        for col in range(n):
            expected_positions.add((row, col))

    if set(chromosome) != expected_positions:
        return False

    return True


def initialize_population(n, population_size, start_position=(0, 0)):
    """
    Create an initial population of chromosomes.
    """

    population = []

    for i in range(population_size):
        chromosome = create_chromosome(n, start_position)
        population.append(chromosome)

    return population


# ----------------------------------------------------------------------
# Fitness
# ----------------------------------------------------------------------
def calculate_fitness(chromosome):
    """
    Count the adjacent pairs in the chromosome that are legal knight moves.
    A complete Knight's Tour requires n*n - 1 legal moves.
    """

    fitness = 0
    for i in range(len(chromosome) - 1):
        current = chromosome[i]
        next_square = chromosome[i + 1]
        if is_knight_move(current, next_square):
            fitness += 1
    return fitness


def evaluate_fitness(population):
    """
    Evaluate the fitness of all chromosomes in the population.
    """

    fitness_scores = []

    for chromosome in population:
        fitness_scores.append(calculate_fitness(chromosome))

    return fitness_scores


# ----------------------------------------------------------------------
# Selection
# ----------------------------------------------------------------------
def tournament_selection(population, fitness_scores, tournament_size=3):
    """
    Select the chromosome with the highest fitness
    from a randomly selected tournament.
    """

    if len(population) == 0:
        print("Population is empty")
        return None

    if len(population) != len(fitness_scores):
        print("Population and fitness scores must have the same length")
        return None

    if tournament_size <= 0:
        print("Tournament size must be greater than zero")
        return None

    if tournament_size > len(population):
        tournament_size = len(population)

    selected_indices = random.sample(range(len(population)), tournament_size)

    best_index = selected_indices[0]

    for i in selected_indices:
        if fitness_scores[i] > fitness_scores[best_index]:
            best_index = i

    return population[best_index].copy()


def selection(population, fitness_scores, num_parents, tournament_size=3):
    """
    Select the required number of parents using tournament selection.
    """

    if len(population) == 0:
        print("Population is empty")
        return None

    if len(population) != len(fitness_scores):
        print("Population and fitness scores must have the same length")
        return None

    if num_parents <= 0:
        print("Number of parents must be greater than zero")
        return None

    parents = []
    for i in range(num_parents):
        winner = tournament_selection(population, fitness_scores, tournament_size)
        if winner is None:
            return None
        parents.append(winner)
    return parents


# ----------------------------------------------------------------------
# Crossover
# ----------------------------------------------------------------------
def order_crossover(parent1, parent2):
    """
    Perform Order Crossover (OX) while keeping
    the starting position fixed.
    """

    if len(parent1) != len(parent2):
        raise ValueError("Parents must have the same length.")
    if parent1[0] != parent2[0]:
        raise ValueError("Parents must have the same starting position.")

    start_position = parent1[0]
    p1 = parent1[1:]
    p2 = parent2[1:]
    size = len(p1)

    if size < 2:
        return parent1.copy(), parent2.copy()

    def create_child(first_parent, second_parent):
        child = [None] * size
        start, end = sorted(random.sample(range(size), 2))

        child[start:end + 1] = first_parent[start:end + 1]

        # set() makes the membership test O(1) instead of O(n)
        used = set(child[start:end + 1])

        current = (end + 1) % size

        for gene in second_parent[end + 1:] + second_parent[:end + 1]:
            if gene not in used:
                while child[current] is not None:
                    current = (current + 1) % size
                child[current] = gene
                used.add(gene)
                current = (current + 1) % size

        return [start_position] + child

    child1 = create_child(p1, p2)
    child2 = create_child(p2, p1)

    return child1, child2


def crossover(parent1, parent2, crossover_rate=1.0):
    """
    Apply Order Crossover with a given probability.
    With probability (1 - crossover_rate) the children are copies
    of the parents.
    """

    if random.random() < crossover_rate:
        return order_crossover(parent1, parent2)

    return parent1.copy(), parent2.copy()


# ----------------------------------------------------------------------
# Mutation
# ----------------------------------------------------------------------
def swap_mutation(chromosome):
    """
    Swap two random positions without changing
    the fixed starting position.
    """

    mutated = chromosome.copy()

    if len(mutated) <= 2:
        return mutated

    index1, index2 = random.sample(range(1, len(mutated)), 2)
    mutated[index1], mutated[index2] = mutated[index2], mutated[index1]

    return mutated


def inversion_mutation(chromosome):
    """
    Reverse a randomly selected segment
    without changing the fixed starting position.
    """

    mutated = chromosome.copy()

    if len(mutated) <= 2:
        return mutated

    start, end = sorted(random.sample(range(1, len(mutated)), 2))
    mutated[start:end + 1] = reversed(mutated[start:end + 1])

    return mutated


def mutation(chromosome, mutation_rate, mutation_method="both"):
    """
    Apply mutation with a given probability.

    mutation_method:
        "both"      -> randomly choose Swap or Inversion (50/50)
        "swap"      -> Swap only
        "inversion" -> Inversion only
    """

    if random.random() < mutation_rate:

        if mutation_method == "swap":
            return swap_mutation(chromosome)

        if mutation_method == "inversion":
            return inversion_mutation(chromosome)

        if mutation_method == "both":
            if random.random() < 0.5:
                return swap_mutation(chromosome)
            return inversion_mutation(chromosome)

        raise ValueError("mutation_method must be 'both', 'swap' or 'inversion'.")

    return chromosome.copy()


# ----------------------------------------------------------------------
# Elitism
# ----------------------------------------------------------------------
def elitism(population, fitness_scores, elite_count):
    """
    Preserve the best chromosomes from the current population.
    """

    if len(population) != len(fitness_scores):
        raise ValueError("Population and fitness scores must have the same length.")
    if elite_count < 0:
        raise ValueError("Elite count cannot be negative.")
    if elite_count > len(population):
        raise ValueError("Elite count cannot exceed population size.")

    sorted_indices = sorted(
        range(len(population)),
        key=lambda i: fitness_scores[i],
        reverse=True
    )

    elites = []
    for i in sorted_indices[:elite_count]:
        elites.append(population[i].copy())

    return elites


# ----------------------------------------------------------------------
# Main Genetic Algorithm
# ----------------------------------------------------------------------
def run_genetic_algorithm(
    n,
    population_size=100,
    generations=500,
    mutation_rate=0.1,
    elite_count=2,
    start_position=(0, 0),
    tournament_size=3,
    crossover_rate=1.0,
    mutation_method="both",
    seed=None,
    local_search=None
):
    """
    Pure Genetic Algorithm for the Knight's Tour problem.

    local_search: optional function (chromosome, n) -> chromosome.
                  Leave it as None for the pure GA. The Memetic Algorithm
                  passes its local search function here.

    Returns a dictionary with:
        success, path, board, nodes_explored, execution_time,
        generations, best_fitness, population_size,
        fitness_evaluations, history
    """

    # Validate parameters
    if not isinstance(n, int) or isinstance(n, bool) or n < 1:
        raise ValueError("Board size must be a positive integer.")

    if not isinstance(population_size, int) or population_size < 2:
        raise ValueError("Population size must be at least 2.")

    if not isinstance(generations, int) or generations < 1:
        raise ValueError("Generations must be at least 1.")

    if not 0 <= mutation_rate <= 1:
        raise ValueError("Mutation rate must be between 0 and 1.")

    if not 0 <= crossover_rate <= 1:
        raise ValueError("Crossover rate must be between 0 and 1.")

    if not isinstance(elite_count, int) or not 0 <= elite_count < population_size:
        raise ValueError("Invalid elite count.")

    if (
        not isinstance(start_position, (tuple, list))
        or len(start_position) != 2
    ):
        raise ValueError("Invalid starting position.")

    row, col = start_position

    if (
        not isinstance(row, int) or isinstance(row, bool)
        or not isinstance(col, int) or isinstance(col, bool)
        or not (0 <= row < n and 0 <= col < n)
    ):
        raise ValueError("Starting position is outside the board.")

    start_position = tuple(start_position)

    # Optional seed for reproducible experiments
    if seed is not None:
        random.seed(seed)

    start_time = time.perf_counter()

    # Initialize population
    population = initialize_population(
        n, population_size, start_position
    )

    # Memetic hook: improve the initial population
    if local_search is not None:
        population = [local_search(c, n) for c in population]

    best_chromosome = None
    best_fitness = -1
    fitness_evaluations = 0
    generations_completed = 0
    history = []   # best fitness found so far, one value per generation

    # Evaluate initial population
    fitness_scores = evaluate_fitness(population)
    fitness_evaluations += len(population)

    for generation in range(generations + 1):

        generations_completed = generation

        # Find the best chromosome
        best_index = fitness_scores.index(max(fitness_scores))

        if fitness_scores[best_index] > best_fitness:
            best_fitness = fitness_scores[best_index]
            best_chromosome = population[best_index].copy()

        history.append(best_fitness)

        # Check for a complete Knight's Tour
        if best_fitness == n * n - 1:
            break

        if generation == generations:
            break

        # Preserve elite chromosomes
        new_population = elitism(
            population,
            fitness_scores,
            elite_count
        )

        # Select parents
        num_parents = population_size - elite_count

        parents = selection(
            population,
            fitness_scores,
            num_parents,
            tournament_size
        )

        # Generate offspring
        parent_index = 0

        while len(new_population) < population_size:

            parent1 = parents[parent_index % len(parents)]
            parent2 = parents[(parent_index + 1) % len(parents)]

            children = crossover(parent1, parent2, crossover_rate)

            for child in children:

                if len(new_population) >= population_size:
                    break

                mutated_child = mutation(child, mutation_rate, mutation_method)

                # Memetic hook: improve the new child
                if local_search is not None:
                    mutated_child = local_search(mutated_child, n)

                new_population.append(mutated_child)

            parent_index += 2

        population = new_population

        # Evaluate new population
        fitness_scores = evaluate_fitness(population)
        fitness_evaluations += len(population)

    execution_time = time.perf_counter() - start_time

    # Validate final solution
    success = (
        best_chromosome is not None
        and best_fitness == n * n - 1
        and validate_tour(best_chromosome, n)
    )

    if success:
        final_path = best_chromosome.copy()
        final_board = path_to_board(final_path, n)
    else:
        final_path = []
        final_board = None

    return {
        "success": success,
        "path": final_path,
        "board": final_board,
        "nodes_explored": None,
        "execution_time": execution_time,
        "generations": generations_completed,
        "best_fitness": best_fitness,
        "population_size": population_size,
        "fitness_evaluations": fitness_evaluations,
        "history": history
    }


# ----------------------------------------------------------------------
# Experiment helper
# ----------------------------------------------------------------------
def test_genetic_algorithm(n=8, total_runs=20, verbose=False, **ga_params):
    """
    Run the GA several times and print/return summary statistics.
    Any run_genetic_algorithm parameter can be passed as a keyword.
    """

    results = []

    for i in range(total_runs):

        result = run_genetic_algorithm(n=n, **ga_params)
        results.append(result)

        if verbose:
            print(
                f"Run {i + 1}/{total_runs} | success={result['success']} | "
                f"best fitness={result['best_fitness']}/{n * n - 1} | "
                f"generations={result['generations']} | "
                f"time={result['execution_time']:.2f}s",
                flush=True
            )

    successful = [r for r in results if r["success"]]

    summary = {
        "n": n,
        "total_runs": total_runs,
        "successful_runs": len(successful),
        "success_rate": len(successful) / total_runs * 100,
        "average_time": sum(r["execution_time"] for r in results) / total_runs,
        "average_best_fitness":
            sum(r["best_fitness"] for r in results) / total_runs,
        "best_fitness_overall": max(r["best_fitness"] for r in results),
        "average_generations_to_success":
            (sum(r["generations"] for r in successful) / len(successful))
            if successful else 0,
        "average_fitness_evaluations":
            sum(r["fitness_evaluations"] for r in results) / total_runs,
        "results": results
    }

    return summary


# ----------------------------------------------------------------------
# Runs only when this file is executed directly (not on import)
# ----------------------------------------------------------------------
if __name__ == "__main__":

    n = 8

    summary = test_genetic_algorithm(
        n=n,
        total_runs=5,
        verbose=True,
        population_size=100,
        generations=500,
        mutation_rate=0.1,
        elite_count=2
    )

    print("\n=== Summary ===")
    print("Board size:", n)
    print("Success rate:", summary["success_rate"], "%")
    print("Average best fitness:", summary["average_best_fitness"], "/", n * n - 1)
    print("Average time:", round(summary["average_time"], 2), "s")
