import random
from common.knights_utils import is_knight_move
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

    Parameters:
        chromosome: A list of board positions.
        n: Size of the chessboard.
        start_position: The required starting square.

    Returns:
        True if the chromosome is valid, otherwise False.
    """

    # Check if chromosome exists
    if chromosome is None:
        return False

    # Check chromosome length
    if len(chromosome) != n * n:
        return False

    # Check starting position
    if len(chromosome) == 0 or chromosome[0] != start_position:
        return False

    # Check for duplicate positions
    if len(set(chromosome)) != len(chromosome):
        return False

    # Create all expected board positions
    expected_positions = set()

    for row in range(n):
        for col in range(n):
            expected_positions.add((row, col))

    # Check that all board positions are present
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

def calculate_fitness(chromosome):
    """
    Calculate the number of consecutive legal knight moves
    starting from the first position.

    Parameters:
        chromosome: A list of board positions.

    Returns:
        The number of consecutive legal moves.

    Notes:
        A complete Knight's Tour requires n*n - 1 legal moves.
        This assumes the chromosome is a valid Full Permutation.
    """

    fitness = 0

    for i in range(len(chromosome) - 1):
        current = chromosome[i]
        next_square = chromosome[i + 1]

        if is_knight_move(current, next_square):
            fitness += 1
        else:
            break

    return fitness

def evaluate_fitness(population):
    """
    Evaluate the fitness of all chromosomes in the population.

    Parameters:
        population: A list of chromosomes.

    Returns:
        A list containing the fitness score of each chromosome.
    """

    fitness_scores = []

    for chromosome in population:
        fitness_scores.append(calculate_fitness(chromosome))

    return fitness_scores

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

def selection(population, fitness_scores, num_parents):
    """
    Select the required number of parents using tournament selection.
    Parameters:
        population: A list of chromosomes.
        fitness_scores: Fitness score of each chromosome.
        num_parents: Number of parents to select.
    Returns:
        A list containing the selected parent chromosomes.
        None if the input data is invalid.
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
        winner = tournament_selection(population, fitness_scores)
        if winner is None:
            return None
        parents.append(winner)
    return parents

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
        current = (end + 1) % size
        for gene in second_parent[end + 1:] + second_parent[:end + 1]:
            if gene not in child:
                child[current] = gene
                current = (current + 1) % size
        return [start_position] + child
    child1 = create_child(p1, p2)
    child2 = create_child(p2, p1)
    return child1, child2
def crossover(parent1, parent2):
    """
    Apply Order Crossover to two parent chromosomes.
    """
    return order_crossover(parent1, parent2)

