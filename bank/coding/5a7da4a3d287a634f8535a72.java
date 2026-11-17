static Node findMirror(Node root) {
    if (root == null) return null;
    Queue<Node> q = new LinkedList<>();
    q.add(root);
    while (!q.isEmpty()) {
        Node cur = q.poll();
        Node tmp = cur.left;
        cur.left = cur.right;
        cur.right = tmp;
        if (cur.left != null) q.add(cur.left);
        if (cur.right != null) q.add(cur.right);
    }
    return root;
}
