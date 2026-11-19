from algorithms.backtracking import solve_backtracking
from common.knights_utils import validate_tour, path_to_board, board_to_path
from common.metrics import collect_metrics, print_metrics

# Test a 5x5 board
n = 5

result = solve_backtracking(n)

print("Solution Found:", result["success"])

if result["success"]:

    path = result["path"]
    board = result["board"]

    # Validate the tour
    print("Valid Tour:", validate_tour(path, n))

    # Check duplicates
    print("Has Duplicates:", len(path) != len(set(path)))

    # Check number of visited squares
    print("Visited Squares:", len(path))

    # Convert path to board
    new_board = path_to_board(path, n)

    # Convert board back to path
    new_path = board_to_path(new_board)

    print("Path Conversion Correct:", new_path == path)

    # Display performance
    metrics = collect_metrics(
        result,
        algorithm="Backtracking",
        board_size=n
    )

    print_metrics(metrics)

    print("\nFinal Board:")

    for row in board:
        print(row)

else:
    print("No solution found.")