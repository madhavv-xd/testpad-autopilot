class Result
{
    static int totalWaysToDistance(int d, int k){
        if (d < 0) return 0;
        long[] ways = new long[d + 1];
        ways[0] = 1;
        for (int i = 1; i <= d; i++) {
            for (int j = 1; j <= k && j <= i; j++) ways[i] += ways[i - j];
        }
        return (int) ways[d];
    }
}
