import numpy as np

class AIPlayer:
    def __init__(self, player_number):
        self.player_number = player_number
        self.type = 'ai'
        self.player_string = 'Player {}:ai'.format(player_number)

    def get_alpha_beta_move(self, board):

        alpha = -np.inf
        beta = np.inf
        best_score = -np.inf
        best_col = 0
        valid_cols = []
        for c in range(board.shape[1]):
            if 0 in board[:, c]:
                valid_cols.append(c)
        for col in valid_cols:
            for r in range(board.shape[0]-1,-1,-1):
                if board[r][col]==0:
                    row=r
                    break
            new_board=board.copy()
            new_board[row][col]=self.player_number
            score = self.min_value(new_board,alpha,beta,depth=5)
            if score > best_score:
                best_score = score
                best_col = col
            alpha = max(alpha, best_score)
        return best_col

    def max_value(self, board, alpha, beta, depth):

        if depth == 0:
            return self.evaluation_function(board)
        v = -np.inf
        valid_cols = []
        for c in range(board.shape[1]):
            if 0 in board[:, c]:
                valid_cols.append(c)
        for col in valid_cols:
            for r in range(board.shape[0]-1, -1, -1):
                if board[r][col] == 0:
                    row = r
                    break
            new_board = board.copy()
            new_board[row][col] = self.player_number
            v = max(v, self.min_value(new_board, alpha, beta, depth-1))
            if v >= beta:
                return v
            alpha = max(alpha, v)
        return v
    def min_value(self,board,alpha,beta,depth):
        opponent=2 if self.player_number==1 else 1
        if depth == 0:
            return self.evaluation_function(board)
        v = np.inf
        valid_cols = []
        for c in range(board.shape[1]):
            if 0 in board[:,c]:
                valid_cols.append(c)
        for col in valid_cols:
            for r in range(board.shape[0]-1,-1,-1):
                if board[r][col]==0:
                    row=r
                    break
            new_board = board.copy()
            new_board[row][col] = opponent
            v = min(v, self.max_value(new_board, alpha, beta, depth-1))
            if v<=alpha:
                return v
            beta = min(beta, v)
        return v
          
        """
        Given the current state of the board, return the next move based on
        the alpha-beta pruning algorithm

        This will play against either itself or a human player

        INPUTS:
        board - a numpy array containing the state of the board using the
                following encoding:
                - the board maintains its same two dimensions
                    - row 0 is the top of the board and so is
                      the last row filled
                - spaces that are unoccupied are marked as 0
                - spaces that are occupied by player 1 have a 1 in them
                - spaces that are occupied by player 2 have a 2 in them

        RETURNS:
        The 0 based index of the column that represents the next move
        """
        raise NotImplementedError('Whoops I don\'t know what to do')

    def get_expectimax_move(self, board):
        best_score=-np.inf
        best_col=0
        # find valid columns
        column_order=[3,2,4,1,5,0,6]
        valid_cols=[c for c in column_order if 0 in board[:, c]]
        for col in valid_cols:
            for r in range(board.shape[0]-1, -1, -1):
                if board[r][col] == 0:
                    row = r
                    break
            new_board = board.copy()
            new_board[row][col] = self.player_number
            score=self.exp_value(new_board, depth=5)
            if score > best_score:
                best_score = score
                best_col = col
        return best_col
    def max_value_ex(self, board, depth):
        if depth==0:
            return self.evaluation_function(board)
        v=-np.inf
        valid_cols=[c for c in range(board.shape[1]) if 0 in board[:,c]]
        for col in valid_cols:
            row=max(r for r in range(board.shape[0]) if board[r][col] == 0)
            new_board = board.copy()
            new_board[row][col] = self.player_number

            v=max(v, self.exp_value(new_board, depth-1))

        return v


    def exp_value(self, board, depth):
        opponent=2 if self.player_number==1 else 1
        if depth==0:
            return self.evaluation_function(board)
        valid_cols=[c for c in range(board.shape[1]) if 0 in board[:,c]]
        probability=1/len(valid_cols)
        value = 0
        for col in valid_cols:
            row = max(r for r in range(board.shape[0]) if board[r][col] == 0)
            new_board = board.copy()
            new_board[row][col] = opponent
            value += probability * self.max_value_ex(new_board, depth-1)
        return value
        """
        Given the current state of the board, return the next move based on
        the expectimax algorithm.

        This will play against the random player, who chooses any valid move
        with equal probability

        INPUTS:
        board - a numpy array containing the state of the board using the
                following encoding:
                - the board maintains its same two dimensions
                    - row 0 is the top of the board and so is
                      the last row filled
                - spaces that are unoccupied are marked as 0
                - spaces that are occupied by player 1 have a 1 in them
                - spaces that are occupied by player 2 have a 2 in them

        RETURNS:
        The 0 based index of the column that represents the next move
        """
        raise NotImplementedError('Whoops I don\'t know what to do')




    def evaluation_function(self, board):
        ai = self.player_number
        opp = 2 if ai ==1 else 1
        empty = 0

        rows = board.shape[0]
        cols = board.shape[1]

        score = 0
        def score_window(window):
            s =0
            AI = window.count(ai)
            OPP = window.count(opp)
            EMPTY = window.count(empty)
            if AI ==4:
                s += 10000
            elif AI == 3 and EMPTY == 1:
                s += 50
            elif AI == 2 and EMPTY == 2:
                s += 10
            if OPP == 4:
                s -= 10000
            elif OPP == 3 and EMPTY == 1:
                s -= 200
            elif OPP == 2 and EMPTY == 2:
                s -= 15                    
            return s
        center = list(board[:,cols//2])
        score += center.count(ai)*6
        score -= center.count(opp)*6
        for r in range(rows):
            row = list(board[r])
            for c in range(cols-3):
                window = row[c:c+4]
                score += score_window(window) 
        for c in range(cols):
            col = list(board[:, c])
            for r in range(rows - 3):
                window = col[r:r+4] 
                score += score_window(window)
        for r in range(rows-3):
            for c in range(cols-3):
                window = [board[r+i][c+i] for i in range(4)]
                score += score_window(window)
        for r in range(3,rows):
            for c in range(cols -3):
                window = [board[r-i][c+i] for i in range(4)]
                score += score_window(window)

        return score                                


        
        
        """
        Given the current stat of the board, return the scalar value that 
        represents the evaluation function for the current player
       
        INPUTS:
        board - a numpy array containing the state of the board using the
                following encoding:
                - the board maintains its same two dimensions
                    - row 0 is the top of the board and so is
                      the last row filled
                - spaces that are unoccupied are marked as 0
                - spaces that are occupied by player 1 have a 1 in them
                - spaces that are occupied by player 2 have a 2 in them

        RETURNS:
        The utility value for the current board
        """
       
       
        return 0


class RandomPlayer:
    def __init__(self, player_number):
        self.player_number = player_number
        self.type = 'random'
        self.player_string = 'Player {}:random'.format(player_number)

    def get_move(self, board):
        """
        Given the current board state select a random column from the available
        valid moves.

        INPUTS:
        board - a numpy array containing the state of the board using the
                following encoding:
                - the board maintains its same two dimensions
                    - row 0 is the top of the board and so is
                      the last row filled
                - spaces that are unoccupied are marked as 0
                - spaces that are occupied by player 1 have a 1 in them
                - spaces that are occupied by player 2 have a 2 in them

        RETURNS:
        The 0 based index of the column that represents the next move
        """
        valid_cols = []
        for col in range(board.shape[1]):
            if 0 in board[:,col]:
                valid_cols.append(col)

        return np.random.choice(valid_cols)


class HumanPlayer:
    def __init__(self, player_number):
        self.player_number = player_number
        self.type = 'human'
        self.player_string = 'Player {}:human'.format(player_number)

    def get_move(self, board):
        """
        Given the current board state returns the human input for next move

        INPUTS:
        board - a numpy array containing the state of the board using the
                following encoding:
                - the board maintains its same two dimensions
                    - row 0 is the top of the board and so is
                      the last row filled
                - spaces that are unoccupied are marked as 0
                - spaces that are occupied by player 1 have a 1 in them
                - spaces that are occupied by player 2 have a 2 in them

        RETURNS:
        The 0 based index of the column that represents the next move
        """

        valid_cols = []
        for i, col in enumerate(board.T):
            if 0 in col:
                valid_cols.append(i)

        move = int(input('Enter your move: '))

        while move not in valid_cols:
            print('Column full, choose from:{}'.format(valid_cols))
            move = int(input('Enter your move: '))

        return move

