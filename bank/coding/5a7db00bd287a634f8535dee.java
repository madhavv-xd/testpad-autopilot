class Result {
    static Node buildSearchTree(int t[], int n) {
        Node root = null;
        for (int i = 0; i < n; i++) {
            Node node = new Node(t[i]);
            if (root == null) {
                root = node;
                continue;
            }
            Node cur = root;
            while (true) {
                if (t[i] < cur.data) {
                    if (cur.leftChild == null) { cur.leftChild = node; break; }
                    cur = cur.leftChild;
                } else {
                    if (cur.rightChild == null) { cur.rightChild = node; break; }
                    cur = cur.rightChild;
                }
            }
        }
        return root;
    }
}
