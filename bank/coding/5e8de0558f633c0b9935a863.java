class Result
{
    static double fractionalKnapsack(int val[], int weight[], int n, int capacity)
    {
        Integer[] idx = new Integer[n];
        for (int i = 0; i < n; i++) idx[i] = i;
        // best value-per-weight first (cross-multiplied to avoid float error)
        java.util.Arrays.sort(idx, (a, b) -> Long.compare((long) val[b] * weight[a], (long) val[a] * weight[b]));
        double total = 0;
        long left = capacity;
        for (int i : idx) {
            if (left <= 0) break;
            if (weight[i] <= left) {
                total += val[i];
                left -= weight[i];
            } else {
                total += (double) val[i] * left / weight[i];
                left = 0;
            }
        }
        return total;
    }
}
