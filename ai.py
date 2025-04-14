import chess

piece_values = {
    chess.PAWN: 1,
    chess.KNIGHT: 3,
    chess.BISHOP: 3,
    chess.ROOK: 5,
    chess.QUEEN: 9,
    chess.KING: 0  # for evaluation only
}

def evaluate_board(board):
    if board.is_checkmate():
        return -99999 if board.turn == chess.WHITE else 99999
    if board.is_stalemate() or board.is_insufficient_material():
        return 0

    mat = 0
    for piece in board.piece_map().values():
        val = piece_values[piece.piece_type]
        mat += val if piece.color == chess.WHITE else -val

    white_board = board.copy()
    white_board.turn = chess.WHITE
    black_board = board.copy()
    black_board.turn = chess.BLACK
    white_moves = len(list(white_board.legal_moves))
    black_moves = len(list(black_board.legal_moves))
    mobility = white_moves - black_moves

    return mat * 100 + 10 * mobility

def evaluate_for(board, ai_color):
    score = evaluate_board(board)
    return score if ai_color == chess.WHITE else -score

def minimax(board, depth, alpha, beta, is_maximizing, ai_color):
    if isinstance(ai_color, str):
        ai_color = chess.WHITE if ai_color == 'White' else chess.BLACK

    if depth == 0 or board.is_game_over():
        return evaluate_for(board, ai_color), None

    best_move = None

    if is_maximizing:
        max_eval = float('-inf')
        for move in board.legal_moves:
            board.push(move)
            eval_score, _ = minimax(board, depth - 1, alpha, beta, False, ai_color)
            board.pop()
            if eval_score > max_eval:
                max_eval = eval_score
                best_move = move
            alpha = max(alpha, eval_score)
            if beta <= alpha:
                break
        return max_eval, best_move

    else:
        min_eval = float('inf')
        moves = list(board.legal_moves)
        moves.sort(key=lambda m: board.is_capture(m), reverse=True)
        for move in moves:
            board.push(move)
            eval_score, _ = minimax(board, depth - 1, alpha, beta, True, ai_color)
            board.pop()
            if eval_score < min_eval:
                min_eval = eval_score
                best_move = move
            beta = min(beta, eval_score)
            if beta <= alpha:
                break
        return min_eval, best_move
