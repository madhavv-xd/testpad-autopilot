class Result {
    static void printCousins(Node root, int k) {
        if (root == null || root.data == k) {
            System.out.print(-1);
            return;
        }
        java.util.ArrayList<Node> level = new java.util.ArrayList<>();
        level.add(root);
        while (!level.isEmpty()) {
            Node parentOfK = null;
            for (Node p : level) {
                if ((p.leftChild != null && p.leftChild.data == k) || (p.rightChild != null && p.rightChild.data == k)) {
                    parentOfK = p;
                    break;
                }
            }
            if (parentOfK != null) {
                StringBuilder sb = new StringBuilder();
                for (Node p : level) {
                    if (p == parentOfK) continue;
                    for (Node c : new Node[]{p.leftChild, p.rightChild}) {
                        if (c != null) {
                            if (sb.length() > 0) sb.append(' ');
                            sb.append(c.data);
                        }
                    }
                }
                System.out.print(sb.length() > 0 ? sb.toString() : "-1");
                return;
            }
            java.util.ArrayList<Node> next = new java.util.ArrayList<>();
            for (Node p : level) {
                if (p.leftChild != null) next.add(p.leftChild);
                if (p.rightChild != null) next.add(p.rightChild);
            }
            level = next;
        }
        System.out.print(-1);
    }
}
