class Result {
    static void printOdd(Node root) {
        if (root == null) return;
        Queue<Node> q = new LinkedList<>();
        q.add(root);
        StringBuilder sb = new StringBuilder();
        int level = 1;
        while (!q.isEmpty()) {
            int size = q.size();
            for (int i = 0; i < size; i++) {
                Node cur = q.poll();
                if (level % 2 == 1) {
                    if (sb.length() > 0) sb.append(' ');
                    sb.append(cur.data);
                }
                if (cur.left != null) q.add(cur.left);
                if (cur.right != null) q.add(cur.right);
            }
            level++;
        }
        System.out.print(sb);
    }
}
