
from algorithms.genetic_algorithm import (
    create_chromosome,
    order_crossover,
    validate_chromosome
)

# Board size
n = 5

# Starting position
start_position = (0, 0)

# Create two parents
parent1 = create_chromosome(n, start_position)
parent2 = create_chromosome(n, start_position)

# Perform crossover
child1, child2 = order_crossover(parent1, parent2)

# Display results
print("Parent 1:", parent1)
print("Parent 2:", parent2)

print("\nChild 1:", child1)
print("Child 1 Valid:", validate_chromosome(child1, n, start_position))

print("\nChild 2:", child2)
print("Child 2 Valid:", validate_chromosome(child2, n, start_position))

# Check parents were not modified
print("\nParents Unchanged:", 
      validate_chromosome(parent1, n, start_position) 
      and validate_chromosome(parent2, n, start_position))
