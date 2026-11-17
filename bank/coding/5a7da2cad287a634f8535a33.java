class Result {
    static int countLeafs(Node root) {
        if (root == null) return 0;
        java.util.ArrayDeque<Node> q = new java.util.ArrayDeque<>();
        q.add(root);
        int leaves = 0;
        while (!q.isEmpty()) {
            Node cur = q.poll();
            if (cur.left == null && cur.right == null) leaves++;
            if (cur.left != null) q.add(cur.left);
            if (cur.right != null) q.add(cur.right);
        }
        return leaves;
    }

    static int countNonLeafs(Node root) {
        if (root == null) return 0;
        java.util.ArrayDeque<Node> q = new java.util.ArrayDeque<>();
        q.add(root);
        int inner = 0;
        while (!q.isEmpty()) {
            Node cur = q.poll();
            if (cur.left != null || cur.right != null) inner++;
            if (cur.left != null) q.add(cur.left);
            if (cur.right != null) q.add(cur.right);
        }
        return inner;
    }
}
