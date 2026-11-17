class Result {
    static boolean pairSum(int arr[], int n, int k) {
        int i = 0, j = n - 1;
        while (i < j) {
            long s = (long) arr[i] + arr[j];
            if (s == k) return true;
            if (s < k) i++; else j--;
        }
        return false;
    }
}
