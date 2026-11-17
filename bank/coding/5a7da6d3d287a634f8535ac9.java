class Result {
    static int areSameTree(Node t1, Node t2) {
        java.util.ArrayDeque<Node[]> q = new java.util.ArrayDeque<>();
        q.add(new Node[]{t1, t2});
        while (!q.isEmpty()) {
            Node[] p = q.poll();
            if (p[0] == null && p[1] == null) continue;
            if (p[0] == null || p[1] == null || p[0].data != p[1].data) return 0;
            q.add(new Node[]{p[0].left, p[1].left});
            q.add(new Node[]{p[0].right, p[1].right});
        }
        return 1;
    }
}
