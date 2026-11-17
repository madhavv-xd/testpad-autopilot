class Result{
    static String inspectStrings(String[] words) {
        java.util.HashMap<String, Integer> freq = new java.util.HashMap<>();
        String best = null;
        int bestCount = 0;
        for (String w : words) {
            int c = freq.merge(w, 1, Integer::sum);
            if (c > bestCount || (c == bestCount && w.compareTo(best) > 0)) {
                bestCount = c;
                best = w;
            }
        }
        return best;
    }
}
