def collect_metrics(result, algorithm="Backtracking", board_size=None):
    if not isinstance(result, dict):
        raise TypeError("Result must be a dictionary.")

    metrics = {
        "algorithm": algorithm,
        "board_size": board_size,
        "success": result.get("success", False),
        "nodes_explored": result.get("nodes_explored", 0),
        "execution_time": result.get("execution_time", 0.0)
    }

    return metrics


def compare_algorithms(results):
    """
    Compare different algorithms using their metrics.

    Results should be a list of metric dictionaries.
    """

    if not results:
        return []

    comparison = []

    for result in results:

        comparison.append({
            "algorithm": result["algorithm"],
            "board_size": result.get("board_size"),
            "success": result["success"],
            "nodes_explored": result["nodes_explored"],
            "execution_time": result["execution_time"]
        })

    # Sort successful algorithms first,
    # then by execution time.
    comparison.sort(
        key=lambda item: (
            not item["success"],
            item["execution_time"]
        )
    )

    return comparison


def print_metrics(metrics):
    """Display algorithm performance."""

    print("\n========== Performance Metrics ==========")

    print("Algorithm:", metrics["algorithm"])
    print("Board Size:", metrics["board_size"])
    print("Success:", metrics["success"])
    print("Nodes Explored:", metrics["nodes_explored"])

    print(
        "Execution Time:",
        f"{metrics['execution_time']:.6f} seconds"
    )

    print("=========================================")


def print_comparison(results):
    """Print a comparison table of algorithms."""

    comparison = compare_algorithms(results)

    print("\n========== Algorithm Comparison ==========")

    print(
        f"{'Algorithm':<18}"
        f"{'Success':<12}"
        f"{'Nodes':<12}"
        f"{'Time (sec)':<15}"
    )

    print("-" * 57)

    for item in comparison:

        print(
            f"{item['algorithm']:<18}"
            f"{str(item['success']):<12}"
            f"{item['nodes_explored']:<12}"
            f"{item['execution_time']:<15.6f}"
        )

    print("=" * 57)