class Result {
    static int getPairsCount(int arr[], int n, int k) {
        java.util.HashSet<Long> seen = new java.util.HashSet<>();
        for (int i = 0; i < n; i++) seen.add((long) arr[i]);
        int count = 0;
        for (int i = 0; i < n; i++) {
            if (seen.contains((long) arr[i] + k)) count++;
        }
        return count;
    }
}
