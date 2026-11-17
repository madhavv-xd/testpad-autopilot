class Result {
    static int jobScheduling(int[] deadlines, int[] profits) {
        int n = deadlines.length, maxD = 0;
        Integer[] idx = new Integer[n];
        for (int i = 0; i < n; i++) {
            idx[i] = i;
            maxD = Math.max(maxD, deadlines[i]);
        }
        java.util.Arrays.sort(idx, (a, b) -> Integer.compare(profits[b], profits[a]));
        // parent[t] = latest free slot <= t (union-find), slot 0 means none
        int[] parent = new int[maxD + 1];
        for (int t = 0; t <= maxD; t++) parent[t] = t;
        long total = 0;
        for (int i : idx) {
            int slot = find(parent, Math.min(deadlines[i], maxD));
            if (slot > 0) {
                total += profits[i];
                parent[slot] = slot - 1;
            }
        }
        return (int) total;
    }

    private static int find(int[] parent, int x) {
        while (parent[x] != x) {
            parent[x] = parent[parent[x]];
            x = parent[x];
        }
        return x;
    }
}
