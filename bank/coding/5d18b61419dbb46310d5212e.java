class Result
{
    static int zeroOneKnapsack(int val[], int weight[], int n, int capacity){
        int[] best = new int[capacity + 1];
        for (int i = 0; i < n; i++) {
            for (int w = capacity; w >= weight[i]; w--) {
                best[w] = Math.max(best[w], best[w - weight[i]] + val[i]);
            }
        }
        return best[capacity];
    }
}
