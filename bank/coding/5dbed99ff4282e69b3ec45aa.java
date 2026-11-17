class Result
{
    static int matrixChainMultiplication(int p[], int n){
        long[][] dp = new long[n + 1][n + 1];
        for (int len = 2; len <= n; len++) {
            for (int i = 1; i + len - 1 <= n; i++) {
                int j = i + len - 1;
                dp[i][j] = Long.MAX_VALUE;
                for (int k = i; k < j; k++) {
                    long c = dp[i][k] + dp[k + 1][j] + (long) p[i - 1] * p[k] * p[j];
                    if (c < dp[i][j]) dp[i][j] = c;
                }
            }
        }
        return (int) dp[1][n];
    }
}
