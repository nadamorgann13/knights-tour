import time
from common.knights_utils import (create_board,get_unvisited_moves,validate_tour,path_to_board)


# Global counter for recursive search nodes
nodes_explored = 0


def get_ordered_moves(position, board):
    """
    Order available moves using Warnsdorff's Rule.

    The move with the smallest number of onward
    unvisited moves is tried first.
    """

    moves = get_unvisited_moves(board, position)

    moves.sort(
        key=lambda move: len(
            get_unvisited_moves(board, move)
        )
    )

    return moves


def undo_move(board, path, position):
    """
    Undo the last move during backtracking.

    Reset the board square to 0
    and remove the position from the path.
    """

    row, col = position

    board[row][col] = 0

    if path and path[-1] == position:
        path.pop()


def backtrack(board, path, position):
    """
    Recursive Backtracking algorithm.

    Returns True if a complete Knight's Tour is found.
    Otherwise, returns False.
    """

    global nodes_explored

    nodes_explored += 1

    n = len(board)

    # Base case: all squares have been visited
    if len(path) == n * n:
        return True

    # Try all available moves in Warnsdorff order
    for next_position in get_ordered_moves(position, board):

        row, col = next_position

        # Make the move
        board[row][col] = len(path) + 1

        path.append(next_position)

        # Recursive search
        if backtrack(board, path, next_position):
            return True

        # Dead end: undo the move
        undo_move(board, path, next_position)

    # No available move leads to a solution
    return False


def find_tour(n, start_position=(0, 0)):
    """
    Find a Knight's Tour for an N x N board.

    Returns a dictionary containing:
    - success
    - path
    - board
    - nodes_explored
    - execution_time
    """

    global nodes_explored

    # Reset the counter
    nodes_explored = 0

    if not isinstance(n, int) or isinstance(n, bool) or n < 1:
        raise ValueError("Board size must be a positive integer.")

    if (
        not isinstance(start_position, (tuple, list))
        or len(start_position) != 2
    ):
        raise ValueError("Start position must be (row, col).")

    row, col = start_position

    if (
        not isinstance(row, int)
        or isinstance(row, bool)
        or not isinstance(col, int)
        or isinstance(col, bool)
        or not (0 <= row < n and 0 <= col < n)
    ):
        raise ValueError("Starting position is outside the board.")

    # Create an empty board
    board = create_board(n)

    # Initialize the path
    path = []

    # Mark the starting position
    board[row][col] = 1
    path.append((row, col))

    # Measure execution time
    start_time = time.perf_counter()

    # Run recursive backtracking
    success = backtrack(board, path, start_position)

    end_time = time.perf_counter()

    execution_time = end_time - start_time

    # Validate the final result
    if success:
        success = validate_tour(path, n)

    if success:
        final_board = path_to_board(path, n)
        final_path = path.copy()
    else:
        final_board = None
        final_path = []

    return {
        "success": success,
        "path": final_path,
        "board": final_board,
        "nodes_explored": nodes_explored,
        "execution_time": execution_time
    }


def solve_backtracking(n):
    """
    Main function to solve Knight's Tour.

    The default starting position is (0, 0).
    """

    return find_tour(n, (0, 0))


def print_solution(result):
    """Display the search result."""

    print("\n========== Knight's Tour Result ==========")

    print("Success:", result["success"])

    print("Nodes Explored:", result["nodes_explored"])

    print(
        "Execution Time:",
        f"{result['execution_time']:.6f} seconds"
    )

    if result["success"]:

        print("\nKnight's Tour Board:")

        for row in result["board"]:
            print(" ".join(f"{cell:3}" for cell in row))

        print("\nPath:")

        print(result["path"])

    else:
        print("No complete tour was found.")

    print("===========================================")


def run_experiments(board_sizes):
    """
    Test Backtracking on different board sizes
    and collect performance metrics.
    """

    from common.metrics import collect_metrics, print_metrics

    all_results = []

    for n in board_sizes:

        print(f"\nTesting Board: {n} x {n}")

        result = solve_backtracking(n)

        metrics = collect_metrics(
            result,
            algorithm="Backtracking",
            board_size=n
        )

        all_results.append(metrics)

        print_metrics(metrics)

    return all_results


if __name__ == "__main__":

    # Test different board sizes
    sizes = [1, 2, 3, 4, 5, 6, 8]

    experiment_results = run_experiments(sizes)