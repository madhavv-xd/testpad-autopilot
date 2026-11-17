class Result
{
    int isSafe(int board[][], int row, int col, int N)
    {
        for (int r = 0; r < row; r++) {
            if (board[r][col] == 1) return 0;
            int d = row - r;
            if (col - d >= 0 && board[r][col - d] == 1) return 0;
            if (col + d < N && board[r][col + d] == 1) return 0;
        }
        return 1;
    }

    // Fills queens row by row (the second argument is the current row) and records every solution.
    boolean solveNQUtil(int board[][], int col, int N, ArrayList<ArrayList<Integer> > sol)
    {
        int row = col;
        if (row == N) {
            ArrayList<Integer> placement = new ArrayList<>();
            for (int r = 0; r < N; r++) {
                for (int c = 0; c < N; c++) {
                    if (board[r][c] == 1) placement.add(c);
                }
            }
            sol.add(placement);
            return true;
        }
        boolean found = false;
        for (int c = 0; c < N; c++) {
            if (isSafe(board, row, c, N) == 1) {
                board[row][c] = 1;
                if (solveNQUtil(board, row + 1, N, sol)) found = true;
                board[row][c] = 0;
            }
        }
        return found;
    }
}
