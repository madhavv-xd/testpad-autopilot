class Result {
    static int findRightSibling(Node root, int key) {
        if (root == null) return -1;
        java.util.ArrayDeque<Node> q = new java.util.ArrayDeque<>();
        q.add(root);
        while (!q.isEmpty()) {
            int size = q.size();
            boolean found = false;
            for (int i = 0; i < size; i++) {
                Node cur = q.poll();
                if (found) return cur.data;
                if (cur.data == key) found = true;
                if (cur.left != null) q.add(cur.left);
                if (cur.right != null) q.add(cur.right);
            }
            if (found) return -1;
        }
        return -1;
    }
}
