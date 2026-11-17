class Result {
    private static int dfs(char[][] b, String w, int i, int r, int c, int m, int n) {
        if (r < 0 || c < 0 || r >= m || c >= n || b[r][c] != w.charAt(i)) return 0;
        if (i == w.length() - 1) return 1;
        char saved = b[r][c];
        b[r][c] = '\0';
        int total = dfs(b, w, i + 1, r + 1, c, m, n) + dfs(b, w, i + 1, r - 1, c, m, n)
                + dfs(b, w, i + 1, r, c + 1, m, n) + dfs(b, w, i + 1, r, c - 1, m, n);
        b[r][c] = saved;
        return total;
    }

    static int countWord(char board[][], String word, int m, int n) {
        if (word.isEmpty()) return 0;
        int count = 0;
        for (int r = 0; r < m; r++)
            for (int c = 0; c < n && c < board[r].length; c++)
                count += dfs(board, word, 0, r, c, m, Math.min(n, board[r].length));
        return count;
    }
}
