class Result {
    static int countIslands(int mat[][], int m, int n){
        boolean[][] seen = new boolean[m][n];
        int[] dr = {1, -1, 0, 0}, dc = {0, 0, 1, -1};
        int islands = 0;
        java.util.ArrayDeque<int[]> q = new java.util.ArrayDeque<>();
        for (int i = 0; i < m; i++) {
            for (int j = 0; j < n; j++) {
                if (mat[i][j] != 1 || seen[i][j]) continue;
                islands++;
                seen[i][j] = true;
                q.add(new int[]{i, j});
                while (!q.isEmpty()) {
                    int[] cur = q.poll();
                    for (int d = 0; d < 4; d++) {
                        int r = cur[0] + dr[d], c = cur[1] + dc[d];
                        if (r >= 0 && c >= 0 && r < m && c < n && mat[r][c] == 1 && !seen[r][c]) {
                            seen[r][c] = true;
                            q.add(new int[]{r, c});
                        }
                    }
                }
            }
        }
        return islands;
    }
}
