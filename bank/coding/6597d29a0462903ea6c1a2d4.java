class Result {
    static int maxFrequency(int A[], int n) {
        java.util.HashMap<Integer, Integer> freq = new java.util.HashMap<>();
        int best = Integer.MAX_VALUE, bestCount = 0;
        for (int i = 0; i < n; i++) {
            int c = freq.merge(A[i], 1, Integer::sum);
            if (c > bestCount || (c == bestCount && A[i] < best)) {
                bestCount = c;
                best = A[i];
            }
        }
        return best;
    }
}
