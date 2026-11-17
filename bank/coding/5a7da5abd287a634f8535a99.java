class Result {
    static void printTopView(Node root) {
        if (root == null) return;
        java.util.TreeMap<Integer, Integer> top = new java.util.TreeMap<>();
        java.util.ArrayDeque<Node> q = new java.util.ArrayDeque<>();
        java.util.ArrayDeque<Integer> hd = new java.util.ArrayDeque<>();
        q.add(root);
        hd.add(0);
        while (!q.isEmpty()) {
            Node cur = q.poll();
            int h = hd.poll();
            top.putIfAbsent(h, cur.data);
            if (cur.left != null) { q.add(cur.left); hd.add(h - 1); }
            if (cur.right != null) { q.add(cur.right); hd.add(h + 1); }
        }
        StringBuilder sb = new StringBuilder();
        for (int v : top.values()) {
            if (sb.length() > 0) sb.append(' ');
            sb.append(v);
        }
        System.out.print(sb);
    }
}
