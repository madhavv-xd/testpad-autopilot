class Result {
    static int lowestCommonAncestor(Node root, int k1, int k2) {
        Node cur = root;
        while (cur != null) {
            if (k1 < cur.data && k2 < cur.data) cur = cur.left;
            else if (k1 > cur.data && k2 > cur.data) cur = cur.right;
            else return cur.data;
        }
        return -1;
    }
}
