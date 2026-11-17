class Result
{
    static int subsetSum(int a[], int n, int sum){
        if (sum == 0) return 1;
        if (sum < 0) {
            // negative targets only reachable with negative numbers; fall back to set-of-sums
            java.util.HashSet<Integer> sums = new java.util.HashSet<>();
            sums.add(0);
            for (int i = 0; i < n; i++) {
                java.util.ArrayList<Integer> add = new java.util.ArrayList<>();
                for (int s : sums) add.add(s + a[i]);
                sums.addAll(add);
                if (sums.contains(sum)) return 1;
            }
            return 0;
        }
        boolean[] can = new boolean[sum + 1];
        can[0] = true;
        for (int i = 0; i < n; i++) {
            int v = a[i];
            if (v <= 0) continue;
            for (int s = sum; s >= v; s--) if (can[s - v]) can[s] = true;
            if (can[sum]) return 1;
        }
        return can[sum] ? 1 : 0;
    }
}
