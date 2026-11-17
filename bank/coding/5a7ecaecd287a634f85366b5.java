class Result
{
    static int connectCost(int lengths[], int n){
        PriorityQueue<Long> heap = new PriorityQueue<>();
        for (int i = 0; i < n; i++) heap.add((long) lengths[i]);
        long cost = 0;
        while (heap.size() > 1) {
            long joined = heap.poll() + heap.poll();
            cost += joined;
            heap.add(joined);
        }
        return (int) cost;
    }
}
