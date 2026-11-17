static void printKLargest(int array[], int n, int k){
    PriorityQueue<Integer> heap = new PriorityQueue<>();
    for (int i = 0; i < n; i++) {
        heap.add(array[i]);
        if (heap.size() > k) heap.poll();
    }
    int[] top = new int[heap.size()];
    for (int i = top.length - 1; i >= 0; i--) top[i] = heap.poll();
    StringBuilder sb = new StringBuilder();
    for (int i = 0; i < top.length; i++) {
        if (i > 0) sb.append(' ');
        sb.append(top[i]);
    }
    System.out.print(sb);
}
