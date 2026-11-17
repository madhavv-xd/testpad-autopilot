static void printInorder(Node root)
{
    Deque<Node> stack = new ArrayDeque<>();
    StringBuilder sb = new StringBuilder();
    Node cur = root;
    while (cur != null || !stack.isEmpty()) {
        while (cur != null) {
            stack.push(cur);
            cur = cur.leftChild;
        }
        cur = stack.pop();
        if (sb.length() > 0) sb.append(' ');
        sb.append(cur.data);
        cur = cur.rightChild;
    }
    System.out.print(sb);
}
