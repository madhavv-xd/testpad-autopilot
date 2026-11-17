class Result {
    static int treeHeight(Node root) {
        if (root == null) return -1;
        java.util.ArrayDeque<Node> q = new java.util.ArrayDeque<>();
        q.add(root);
        int height = -1;
        while (!q.isEmpty()) {
            height++;
            for (int size = q.size(); size > 0; size--) {
                Node cur = q.poll();
                if (cur.left != null) q.add(cur.left);
                if (cur.right != null) q.add(cur.right);
            }
        }
        return height;
    }
}
