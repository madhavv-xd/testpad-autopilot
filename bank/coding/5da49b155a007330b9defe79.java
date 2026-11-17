class Result {
    public static int solveMaze(int maze[][], int size) {
        if (size <= 0 || maze[0][0] != 0 || maze[size - 1][size - 1] != 0) return 0;
        long[][] ways = new long[size][size];
        for (int i = 0; i < size; i++) {
            for (int j = 0; j < size; j++) {
                if (maze[i][j] != 0) continue;
                if (i == 0 && j == 0) {
                    ways[i][j] = 1;
                    continue;
                }
                if (i > 0) ways[i][j] += ways[i - 1][j];
                if (j > 0) ways[i][j] += ways[i][j - 1];
            }
        }
        return (int) ways[size - 1][size - 1];
    }
}
