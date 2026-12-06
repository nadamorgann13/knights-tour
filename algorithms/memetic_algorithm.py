import random
import time

from genetic_algorithm import(
    initialize_population,
    evaluate_fitness,
    selection,
    crossover,
    mutation,
    elitism
)

from algorithms.local_search import apply_local_search
from common.knights_utils import validate_tour
from common.knights_utils import path_to_board

def initialize_memetic_algorithm(n,config):
    population_size=config.get("population_size",100)
    start_position = tuple(config.get("start_position", (0, 0)))
    population=initialize_population(
        n,
        population_size,
        start_position
    )
    return population

def select_individuals_for_local_search(population,rate,fitness_scores):
    if not population or rate <=0:
        return []
    number_to_select=int(len(population)*rate)
    if number_to_select==0:
        number_to_select=1
    ranked_indices=sorted(
        range(len(population)),
        key=lambda i:fitness_scores[i],
        reverse=True
    )
    top_count=number_to_select//2
    selected_indices=ranked_indices[:top_count]
    remaining_indices=[
        i for i in range(len(population))
        if i not in selected_indices
    ]
    random_count=number_to_select-len(selected_indices)
    selected_indices.extend(
        random.sample(
            remaining_indices,
            min(random_count,len(remaining_indices))
        )
    )
    return selected_indices

def apply_local_search_to_population(population,n,config):
    rate=config.get("local_search_rate",0.2)
    iterations=config.get("local_search_iterations",10)
    fitness_scores=evaluate_fitness(population)
    selected_indices=select_individuals_for_local_search(
        population,
        rate,
        fitness_scores
    )
    improved_population=population.copy()
    for index in selected_indices:
        chromosome=improved_population[index]
        improved_chromosome=apply_local_search(
            chromosome,
            n,
            iterations
        )
        improved_population[index]=improved_chromosome
    return improved_population

def integrate_local_search(population,n,config):
    population=apply_local_search_to_population(
        population,
        n,
        config
    )
    return population

def update_best_solution(population,fitness_scores):
    if not population or  not fitness_scores:
        return None,0
    best_index=fitness_scores.index(max(fitness_scores))
    best_chromosome=population[best_index].copy()
    best_fitness=fitness_scores[best_index]
    return best_chromosome,best_fitness

def run_memetic_algorithm(n,config):
    population_size=config.get("population_size",100)
    generations=config.get("max_generations",500)
    mutation_rate=config.get("mutation_rate",0.1)
    crossover_rate=config.get("crossover_rate",1.0)
    elite_count=config.get("elitism_count",2)
    tournament_size=config.get("tournament_size",3)
    mutation_method=config.get("mutation_method","both")
    start_time=time.perf_counter()
    population=initialize_memetic_algorithm(n,config)
    population=integrate_local_search(
            population,
            n,
            config
        )
    best_chromosome=None
    best_fitness=-1
    generations_completed=0
    fitness_evaluations=0
    history=[]
    for generation in range(generations+1):
        fitness_scores=evaluate_fitness(population)
        fitness_evaluations+=len(population)
        current_best,current_fitness=update_best_solution(
            population,
            fitness_scores
        )
        if current_fitness>best_fitness:
            best_fitness=current_fitness
            best_chromosome=current_best.copy()
        generations_completed=generation
        history.append(best_fitness)
        if best_fitness==n*n-1:
            break
        if generation == generations:
            break
        new_population=elitism(
            population,
            fitness_scores,
            elite_count
        )
        num_parents=population_size - elite_count
        parents=selection(
            population,
            fitness_scores,
            num_parents,
            tournament_size
        )
        parent_index=0
        while len(new_population)<population_size:
            parent1=parents[parent_index%len(parents)]
            parent2=parents[(parent_index+1)%len(parents)]
            children=crossover(
                parent1,
                parent2,
                crossover_rate
            )
            for child in children:
                if len(new_population)>=population_size:
                    break
                mutated_child=mutation(
                    child,
                    mutation_rate,
                    mutation_method
                )
                new_population.append(mutated_child)
            parent_index+=2
        population=integrate_local_search(
            new_population,
            n,
            config
        )
    execution_time=time.perf_counter()-start_time
    success=(
        best_chromosome is not None
        and best_fitness== n*n-1
        and validate_tour(best_chromosome,n)
    )
    if success:
        final_path=best_chromosome.copy()
        final_board=path_to_board(final_path,n)
    else:
        final_path=[]
        final_board=None
    return{
        "algorithm":"Memetic Algorithm",
        "success":success,
        "path":final_path,
        "board":final_board,
        "nodes_explored":None,
        "execution_time":execution_time,
        "iterations":None,
        "generations":generations_completed,
        "best_fitness":best_fitness,
        "population_size":population_size,
        "fitness_evaluations":fitness_evaluations,
        "history":history,
        "message":(
            "Tour found successfully"
            if success
            else "No complete tour found"
        )
    }
GUI_CONFIG = {
    "population_size": 100,
    "max_generations": 500,
    "mutation_rate": 0.2,
    "crossover_rate": 1.0,
    "elitism_count": 2,
    "tournament_size": 3,
    "mutation_method": "both",
    "local_search_rate": 0.1,
    "local_search_iterations": 30,
    "start_position": (0, 0),
}

def solve_memetic(n):
    """Entry point used by the GUI."""
    return run_memetic_algorithm(n, GUI_CONFIG)