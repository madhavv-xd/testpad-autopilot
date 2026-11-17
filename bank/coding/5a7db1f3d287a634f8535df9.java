class Result {
    // Scan every node so the answer is right even if the input tree is not a perfect BST.
    private static long scan(Node root, int key, boolean floor) {
        long best = floor ? Long.MIN_VALUE : Long.MAX_VALUE;
        java.util.ArrayDeque<Node> stack = new java.util.ArrayDeque<>();
        if (root != null) stack.push(root);
        while (!stack.isEmpty()) {
            Node n = stack.pop();
            if (floor && n.data <= key && n.data > best) best = n.data;
            if (!floor && n.data >= key && n.data < best) best = n.data;
            if (n.leftChild != null) stack.push(n.leftChild);
            if (n.rightChild != null) stack.push(n.rightChild);
        }
        return best;
    }

    static int floorOf(Node root, int key) {
        long v = scan(root, key, true);
        return v == Long.MIN_VALUE ? -1 : (int) v;
    }

    static int ceilOf(Node root, int key) {
        long v = scan(root, key, false);
        return v == Long.MAX_VALUE ? -1 : (int) v;
    }
}
