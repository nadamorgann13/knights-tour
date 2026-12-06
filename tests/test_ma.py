from algorithms.memetic_algorithm import run_memetic_algorithm

config = {
    "population_size": 100,
    "max_generations": 500,
    "mutation_rate": 0.2,
    "crossover_rate": 1.0,
    "elitism_count": 2,
    "tournament_size": 3,
    "mutation_method": "both",
    "local_search_rate": 0.1,
    "local_search_iterations": 30,
    "start_position": (0, 0)
}

success_count = 0

for i in range(5):
    result = run_memetic_algorithm(8, config)

    if result["success"]:
        success_count += 1

    print("\nRun:", i + 1)
    print("Success:", result["success"])
    print("Best Fitness:", result["best_fitness"], "/ 63")
    print("Execution Time:", round(result["execution_time"], 2), "seconds")
    print("Generations:", result["generations"])

print("\nFinal Results")
print("Successful Runs:", success_count, "/ 5")
print("Success Rate:", (success_count / 5) * 100, "%")