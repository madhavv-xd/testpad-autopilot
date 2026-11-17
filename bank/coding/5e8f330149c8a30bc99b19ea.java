class Result {
    static int intervalScheduling(int[] start, int[] end) {
        int n = start.length;
        Integer[] idx = new Integer[n];
        for (int i = 0; i < n; i++) idx[i] = i;
        java.util.Arrays.sort(idx, (a, b) -> end[a] != end[b] ? Integer.compare(end[a], end[b]) : Integer.compare(start[a], start[b]));
        int count = 0;
        long lastEnd = Long.MIN_VALUE;
        for (int i : idx) {
            if (start[i] >= lastEnd) {
                count++;
                lastEnd = end[i];
            }
        }
        return count;
    }
}
