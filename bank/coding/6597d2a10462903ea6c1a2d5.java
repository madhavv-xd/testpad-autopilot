class Result {
    static int kthDistinctElement(int arr[], int N, int K) {
        java.util.HashMap<Integer, Integer> freq = new java.util.HashMap<>();
        for (int i = 0; i < N; i++) freq.merge(arr[i], 1, Integer::sum);
        for (int i = 0; i < N; i++) {
            if (freq.get(arr[i]) == 1 && --K == 0) return arr[i];
        }
        return 0;
    }
}
