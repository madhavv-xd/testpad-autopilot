class Result
{
    static int minCostPath(int cost[][], int m, int n){
        long[][] dp = new long[m][n];
        for (int i = 0; i < m; i++) {
            for (int j = 0; j < n; j++) {
                long best;
                if (i == 0 && j == 0) best = 0;
                else {
                    best = Long.MAX_VALUE;
                    if (i > 0) best = Math.min(best, dp[i - 1][j]);
                    if (j > 0) best = Math.min(best, dp[i][j - 1]);
                    if (i > 0 && j > 0) best = Math.min(best, dp[i - 1][j - 1]);
                }
                dp[i][j] = best + cost[i][j];
            }
        }
        return (int) dp[m - 1][n - 1];
    }
}
