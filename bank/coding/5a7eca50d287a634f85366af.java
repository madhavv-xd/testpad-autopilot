static void maxHeapify(int array[], int n, int i)
{
    while (true) {
        int largest = i, l = 2 * i + 1, r = 2 * i + 2;
        if (l < n && array[l] > array[largest]) largest = l;
        if (r < n && array[r] > array[largest]) largest = r;
        if (largest == i) return;
        int tmp = array[i]; array[i] = array[largest]; array[largest] = tmp;
        i = largest;
    }
}

static void modifyMintoMax(int array[], int n)
{
    for (int i = (n - 2) / 2; i >= 0; i--) maxHeapify(array, n, i);
}
