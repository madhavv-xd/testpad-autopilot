class Result
{
    static int isArrayDivisibleInPairs(int a[], int n, int k){
        if (n % 2 != 0) return 0;
        int[] rem = new int[k];
        for (int i = 0; i < n; i++) rem[((a[i] % k) + k) % k]++;
        if (rem[0] % 2 != 0) return 0;
        for (int r = 1; r <= k / 2; r++) {
            if (r * 2 == k) {
                if (rem[r] % 2 != 0) return 0;
            } else if (rem[r] != rem[k - r]) {
                return 0;
            }
        }
        return 1;
    }
}
