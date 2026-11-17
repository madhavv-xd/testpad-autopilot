class Result {
    static int isFoldable(Node root) {
        if (root == null) return 1;
        java.util.ArrayDeque<Node[]> q = new java.util.ArrayDeque<>();
        q.add(new Node[]{root.left, root.right});
        while (!q.isEmpty()) {
            Node[] pair = q.poll();
            Node a = pair[0], b = pair[1];
            if (a == null && b == null) continue;
            if (a == null || b == null) return 0;
            q.add(new Node[]{a.left, b.right});
            q.add(new Node[]{a.right, b.left});
        }
        return 1;
    }
}
