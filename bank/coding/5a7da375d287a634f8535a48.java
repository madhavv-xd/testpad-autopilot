static void printAllPaths(Node root) {
    if (root == null) return;
    StringBuilder sb = new StringBuilder();
    int[] path = new int[16];
    int paths = 0;
    // iterative DFS (left before right) so deep trees cannot overflow the call stack
    Deque<Object[]> stack = new ArrayDeque<>();
    stack.push(new Object[]{root, 0});
    while (!stack.isEmpty()) {
        Object[] top = stack.pop();
        Node node = (Node) top[0];
        int depth = (Integer) top[1];
        if (depth >= path.length) path = Arrays.copyOf(path, path.length * 2);
        path[depth] = node.data;
        if (node.left == null && node.right == null) {
            for (int i = 0; i <= depth; i++) sb.append(path[i]).append(' ');
            sb.append(depth).append('\n');
            paths++;
            continue;
        }
        if (node.right != null) stack.push(new Object[]{node.right, depth + 1});
        if (node.left != null) stack.push(new Object[]{node.left, depth + 1});
    }
    sb.append(paths);
    System.out.println(sb);
}
