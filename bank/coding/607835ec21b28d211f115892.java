class Result {
    static int shortestPath(int mat[][], int srcR, int srcC, int destR, int destC, int m, int n){
        if (srcR < 0 || srcC < 0 || destR < 0 || destC < 0 || srcR >= m || destR >= m || srcC >= n || destC >= n) return -1;
        if (mat[srcR][srcC] != 1 || mat[destR][destC] != 1) return -1;
        int[][] dist = new int[m][n];
        for (int[] row : dist) java.util.Arrays.fill(row, -1);
        int[] dr = {1, -1, 0, 0}, dc = {0, 0, 1, -1};
        java.util.ArrayDeque<int[]> q = new java.util.ArrayDeque<>();
        dist[srcR][srcC] = 0;
        q.add(new int[]{srcR, srcC});
        while (!q.isEmpty()) {
            int[] cur = q.poll();
            if (cur[0] == destR && cur[1] == destC) return dist[destR][destC];
            for (int d = 0; d < 4; d++) {
                int r = cur[0] + dr[d], c = cur[1] + dc[d];
                if (r >= 0 && c >= 0 && r < m && c < n && mat[r][c] == 1 && dist[r][c] == -1) {
                    dist[r][c] = dist[cur[0]][cur[1]] + 1;
                    q.add(new int[]{r, c});
                }
            }
        }
        return -1;
    }
}
