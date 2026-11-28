class Solution {
    public int[] kLargest(int[] arr, int k) {
        PriorityQueue<Integer> heap = new PriorityQueue<>();
        for (int x : arr) {
            heap.offer(x);
            if (heap.size() > k) heap.poll();
        }
        int[] res = new int[heap.size()];
        for (int i = 0; i < res.length; i++) res[i] = heap.poll();
        return res;
    }
}
