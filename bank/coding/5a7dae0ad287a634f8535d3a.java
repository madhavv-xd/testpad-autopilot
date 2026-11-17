class Result {
    static int isBinarySearchTree(Node root) {
        if (root == null) return 1;
        java.util.ArrayDeque<Object[]> q = new java.util.ArrayDeque<>();
        q.add(new Object[]{root, Long.MIN_VALUE, Long.MAX_VALUE});
        while (!q.isEmpty()) {
            Object[] e = q.poll();
            Node n = (Node) e[0];
            long lo = (Long) e[1], hi = (Long) e[2];
            if (n.data <= lo || n.data >= hi) return 0;
            if (n.left != null) q.add(new Object[]{n.left, lo, (long) n.data});
            if (n.right != null) q.add(new Object[]{n.right, (long) n.data, hi});
        }
        return 1;
    }
}
