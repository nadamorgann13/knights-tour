
from algorithms.genetic_algorithm import run_genetic_algorithm

total_runs = 10

successful_runs = 0
failed_runs = 0

execution_times = []
successful_generations = []
best_fitness_scores = []

print("========== ERX Genetic Algorithm Test ==========")
print("Board Size: 8x8")
print("Total Runs:", total_runs)

for run in range(1, total_runs + 1):

    result = run_genetic_algorithm(
        n=8,
        population_size=100,
        generations=500,
        mutation_rate=0.05,
        elite_count=2
    )

    success = result["success"]
    fitness = result["best_fitness"]
    execution_time = result["execution_time"]
    generations = result["generations"]

    execution_times.append(execution_time)
    best_fitness_scores.append(fitness)

    if success:
        successful_runs += 1
        successful_generations.append(generations)
    else:
        failed_runs += 1

    print(f"\nRun {run}:")
    print("Success:", success)
    print("Best Fitness:", fitness, "/", 63)
    print("Generations:", generations)
    print("Execution Time:", round(execution_time, 3), "seconds")


success_rate = (successful_runs / total_runs) * 100

average_execution_time = (
    sum(execution_times) / total_runs
)

average_best_fitness = (
    sum(best_fitness_scores) / total_runs
)

average_successful_generations = (
    sum(successful_generations) / len(successful_generations)
    if successful_generations else 0
)

print("\n========== Final Results ==========")

print("Total Runs:", total_runs)
print("Successful Runs:", successful_runs)
print("Failed Runs:", failed_runs)

print("Success Rate:", round(success_rate, 2), "%")

print(
    "Average Best Fitness:",
    round(average_best_fitness, 2),
    "/ 63"
)

print(
    "Average Execution Time:",
    round(average_execution_time, 3),
    "seconds"
)

print(
    "Average Generations (Successful Runs):",
    round(average_successful_generations, 2)
)

