class Result {
    static int searchRotatedSortedArray(int arr[], int k) {
        int lo = 0, hi = arr.length - 1;
        while (lo <= hi) {
            int mid = (lo + hi) >>> 1;
            if (arr[mid] == k) return mid;
            if (arr[lo] <= arr[mid]) {
                if (k >= arr[lo] && k < arr[mid]) hi = mid - 1; else lo = mid + 1;
            } else {
                if (k > arr[mid] && k <= arr[hi]) lo = mid + 1; else hi = mid - 1;
            }
        }
        return -1;
    }
}
