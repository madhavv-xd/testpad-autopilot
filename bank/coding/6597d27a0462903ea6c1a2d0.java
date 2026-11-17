class Result
{
    static int largSubArray(int ar[], int n){
        java.util.HashMap<Long, Integer> firstSeen = new java.util.HashMap<>();
        firstSeen.put(0L, -1);
        long sum = 0;
        int best = -1;
        for (int i = 0; i < n; i++) {
            sum += ar[i];
            Integer j = firstSeen.get(sum);
            if (j != null) best = Math.max(best, i - j);
            else firstSeen.put(sum, i);
        }
        return best;
    }
}
