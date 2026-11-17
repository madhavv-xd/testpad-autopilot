class Result {
    static int getPairsCount(int arr[], int n, int k) {
        long count = 0;
        int i = 0, j = n - 1;
        while (i < j) {
            long s = (long) arr[i] + arr[j];
            if (s < k) {
                i++;
            } else if (s > k) {
                j--;
            } else if (arr[i] == arr[j]) {
                long m = j - i + 1;
                count += m * (m - 1) / 2;
                break;
            } else {
                int a = arr[i], b = arr[j];
                long ci = 0, cj = 0;
                while (i <= j && arr[i] == a) { i++; ci++; }
                while (j >= i && arr[j] == b) { j--; cj++; }
                count += ci * cj;
            }
        }
        return (int) count;
    }
}
