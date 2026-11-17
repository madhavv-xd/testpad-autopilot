class Result {
    static void activitySelection(int[] start, int[] finish) {
        int n = start.length;
        Integer[] idx = new Integer[n];
        for (int i = 0; i < n; i++) idx[i] = i;
        java.util.Arrays.sort(idx, (a, b) -> Integer.compare(finish[a], finish[b]));
        int[] picked = new int[n];
        int count = 0;
        long lastEnd = Long.MIN_VALUE;
        for (int i : idx) {
            if (start[i] >= lastEnd) {
                picked[count++] = start[i];
                lastEnd = finish[i];
            }
        }
        java.util.Arrays.sort(picked, 0, count);
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < count; i++) {
            if (i > 0) sb.append(' ');
            sb.append(picked[i]);
        }
        System.out.println(sb);
    }
}
