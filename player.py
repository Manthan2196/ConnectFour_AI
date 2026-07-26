import numpy as np


class BasePlayer:
    ROWS = 6
    COLS = 7

    def __init__(self, player_number):
        self.player_number = player_number
        self.type = "base"
        self.player_string = f"Player {player_number}:{self.type}"

    def get_valid_columns(self, board):
        return [col for col in range(board.shape[1]) if 0 in board[:, col]]

    def put_piece_board(self, board, col, player=None):
        piece = self.player_number if player is None else player
        next_board = board.copy()
        for row in range(board.shape[0] - 1, -1, -1):
            if next_board[row][col] == 0:
                next_board[row][col] = piece
                return next_board
        raise ValueError(f"Column {col} is full")

    def check_win(self, board, player=None):
        piece = self.player_number if player is None else player

        for row in range(self.ROWS):
            for col in range(self.COLS - 3):
                if all(board[row][col + offset] == piece for offset in range(4)):
                    return True

        for row in range(self.ROWS - 3):
            for col in range(self.COLS):
                if all(board[row + offset][col] == piece for offset in range(4)):
                    return True

        for row in range(self.ROWS - 3):
            for col in range(self.COLS - 3):
                if all(board[row + offset][col + offset] == piece for offset in range(4)):
                    return True

        for row in range(3, self.ROWS):
            for col in range(self.COLS - 3):
                if all(board[row - offset][col + offset] == piece for offset in range(4)):
                    return True

        return False

    def is_terminal(self, board):
        return (
            self.check_win(board, 1)
            or self.check_win(board, 2)
            or len(self.get_valid_columns(board)) == 0
        )


class AIPlayer(BasePlayer):
    def __init__(self, player_number):
        super().__init__(player_number)
        self.type = "ai"
        self.player_string = f"Player {player_number}:ai"

    def get_alpha_beta_move(self, board, depth_limit=5):
        alpha = -np.inf
        beta = np.inf
        best_score = -np.inf
        valid_cols = self.ordered_columns(board)
        best_col = valid_cols[0]

        for col in valid_cols:
            new_board = self.put_piece_board(board, col, self.player_number)
            score = self.min_value(new_board, alpha, beta, depth_limit - 1)
            if score > best_score:
                best_score = score
                best_col = col
            alpha = max(alpha, best_score)

        return best_col

    def min_value(self, board, alpha, beta, depth):
        opponent = 2 if self.player_number == 1 else 1
        if depth == 0 or self.is_terminal(board):
            return self.evaluation_function(board)

        value = np.inf
        for col in self.ordered_columns(board):
            new_board = self.put_piece_board(board, col, opponent)
            value = min(value, self.max_value(new_board, alpha, beta, depth - 1))
            if value <= alpha:
                return value
            beta = min(beta, value)
        return value

    def max_value(self, board, alpha, beta, depth):
        if depth == 0 or self.is_terminal(board):
            return self.evaluation_function(board)

        value = -np.inf
        for col in self.ordered_columns(board):
            new_board = self.put_piece_board(board, col, self.player_number)
            value = max(value, self.min_value(new_board, alpha, beta, depth - 1))
            if value >= beta:
                return value
            alpha = max(alpha, value)
        return value

    def get_expectimax_move(self, board, depth_limit=5):
        best_score = -np.inf
        valid_cols = self.ordered_columns(board)
        best_col = valid_cols[0]

        for col in valid_cols:
            new_board = self.put_piece_board(board, col, self.player_number)
            score = self.exp_value(new_board, depth_limit - 1)
            if score > best_score:
                best_score = score
                best_col = col

        return best_col

    def max_value_ex(self, board, depth):
        if depth == 0 or self.is_terminal(board):
            return self.evaluation_function(board)

        value = -np.inf
        for col in self.ordered_columns(board):
            new_board = self.put_piece_board(board, col, self.player_number)
            value = max(value, self.exp_value(new_board, depth - 1))
        return value

    def exp_value(self, board, depth):
        opponent = 2 if self.player_number == 1 else 1
        valid_cols = self.get_valid_columns(board)
        if depth == 0 or self.is_terminal(board) or not valid_cols:
            return self.evaluation_function(board)

        probability = 1 / len(valid_cols)
        value = 0
        for col in valid_cols:
            new_board = self.put_piece_board(board, col, opponent)
            value += probability * self.max_value_ex(new_board, depth - 1)
        return value

    def ordered_columns(self, board):
        preferred_order = [3, 2, 4, 1, 5, 0, 6]
        valid = set(self.get_valid_columns(board))
        return [col for col in preferred_order if col in valid]

    def evaluation_function(self, board):
        ai = self.player_number
        opp = 2 if ai == 1 else 1
        empty = 0
        rows, cols = board.shape
        score = 0

        def score_window(window):
            local_score = 0
            ai_count = window.count(ai)
            opp_count = window.count(opp)
            empty_count = window.count(empty)

            if ai_count == 4:
                local_score += 10000
            elif ai_count == 3 and empty_count == 1:
                local_score += 50
            elif ai_count == 2 and empty_count == 2:
                local_score += 10

            if opp_count == 4:
                local_score -= 10000
            elif opp_count == 3 and empty_count == 1:
                local_score -= 200
            elif opp_count == 2 and empty_count == 2:
                local_score -= 15

            return local_score

        center_column = list(board[:, cols // 2])
        score += center_column.count(ai) * 6
        score -= center_column.count(opp) * 6

        for row in range(rows):
            row_values = list(board[row])
            for col in range(cols - 3):
                score += score_window(row_values[col : col + 4])

        for col in range(cols):
            col_values = list(board[:, col])
            for row in range(rows - 3):
                score += score_window(col_values[row : row + 4])

        for row in range(rows - 3):
            for col in range(cols - 3):
                score += score_window([board[row + i][col + i] for i in range(4)])

        for row in range(3, rows):
            for col in range(cols - 3):
                score += score_window([board[row - i][col + i] for i in range(4)])

        return score


class RandomPlayer(BasePlayer):
    def __init__(self, player_number):
        super().__init__(player_number)
        self.type = "random"
        self.player_string = f"Player {player_number}:random"

    def get_move(self, board):
        return int(np.random.choice(self.get_valid_columns(board)))


class HumanPlayer(BasePlayer):
    def __init__(self, player_number):
        super().__init__(player_number)
        self.type = "human"
        self.player_string = f"Player {player_number}:human"

