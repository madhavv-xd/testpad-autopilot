static int isMaxHeap(int array[], int n){
    for (int i = 1; i < n; i++) {
        if (array[(i - 1) / 2] < array[i]) return 0;
    }
    return 1;
}
