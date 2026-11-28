class Solution {
    public int[] sortStack(int[] arr) {
        Deque<Integer> input = new ArrayDeque<>();
        for (int i = arr.length - 1; i >= 0; i--) input.push(arr[i]);
        Deque<Integer> temp = new ArrayDeque<>();  // largest kept at its bottom, smallest on top
        while (!input.isEmpty()) {
            int x = input.pop();
            while (!temp.isEmpty() && temp.peek() < x) input.push(temp.pop());
            temp.push(x);
        }
        int[] res = new int[arr.length];
        for (int i = 0; i < res.length; i++) res[i] = temp.pop();
        return res;
    }
}
