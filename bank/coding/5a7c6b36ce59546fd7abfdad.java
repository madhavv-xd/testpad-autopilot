static Node buildTree(int arr[], int n) {
    if (n <= 0) return null;
    Node[] nodes = new Node[n];
    for (int i = 0; i < n; i++) nodes[i] = new Node(arr[i]);
    for (int i = 0; i < n; i++) {
        if (2 * i + 1 < n) nodes[i].left = nodes[2 * i + 1];
        if (2 * i + 2 < n) nodes[i].right = nodes[2 * i + 2];
    }
    return nodes[0];
}
