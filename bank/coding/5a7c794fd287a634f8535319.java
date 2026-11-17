class Result {
    private static java.util.HashMap<Integer, Integer> pos;
    private static int postIdx;

    private static Node build(int[] in, int[] post, int lo, int hi) {
        if (lo > hi) return null;
        Node root = new Node(post[postIdx--]);
        int mid = pos.get(root.data);
        root.rightChild = build(in, post, mid + 1, hi);
        root.leftChild = build(in, post, lo, mid - 1);
        return root;
    }

    static Node buildTree(int in[], int post[], int N) {
        pos = new java.util.HashMap<>();
        for (int i = 0; i < N; i++) pos.put(in[i], i);
        postIdx = N - 1;
        return build(in, post, 0, N - 1);
    }
}
