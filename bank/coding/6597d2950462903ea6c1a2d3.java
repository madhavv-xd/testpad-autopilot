class Result {
    static int arraysEqualorNot(int[] A, int[] B) {
        if (A.length != B.length) return 0;
        java.util.HashMap<Integer, Integer> freq = new java.util.HashMap<>();
        for (int x : A) freq.merge(x, 1, Integer::sum);
        for (int x : B) {
            Integer c = freq.get(x);
            if (c == null || c == 0) return 0;
            freq.put(x, c - 1);
        }
        return 1;
    }
}
