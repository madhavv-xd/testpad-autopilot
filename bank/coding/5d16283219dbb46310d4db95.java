class Result {
    private static boolean canPlace(int[][] g, int r, int c, int v) {
        for (int i = 0; i < 9; i++) {
            if (g[r][i] == v || g[i][c] == v) return false;
        }
        int br = r / 3 * 3, bc = c / 3 * 3;
        for (int i = br; i < br + 3; i++)
            for (int j = bc; j < bc + 3; j++)
                if (g[i][j] == v) return false;
        return true;
    }

    private static boolean solve(int[][] g) {
        for (int r = 0; r < 9; r++) {
            for (int c = 0; c < 9; c++) {
                if (g[r][c] != 0) continue;
                for (int v = 1; v <= 9; v++) {
                    if (canPlace(g, r, c, v)) {
                        g[r][c] = v;
                        if (solve(g)) return true;
                        g[r][c] = 0;
                    }
                }
                return false;
            }
        }
        return true;
    }

    static int solveSudoku(int mat[][])
    {
        // reject out-of-range or clashing prefilled entries before searching
        for (int r = 0; r < 9; r++) {
            for (int c = 0; c < 9; c++) {
                int v = mat[r][c];
                if (v < 0 || v > 9) return -1;
                if (v == 0) continue;
                mat[r][c] = 0;
                boolean ok = canPlace(mat, r, c, v);
                mat[r][c] = v;
                if (!ok) return -1;
            }
        }
        return solve(mat) ? 1 : -1;
    }
}
