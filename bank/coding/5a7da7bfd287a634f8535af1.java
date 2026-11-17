class Result {
    static int evaluateTree(Node t1) {
        if (t1 == null) return 0;
        if (t1.leftChild == null && t1.rightChild == null) return t1.data;
        int a = evaluateTree(t1.leftChild);
        int b = evaluateTree(t1.rightChild);
        switch (t1.data) {
            case 43: return a + b;
            case 45: return a - b;
            case 42: return a * b;
            case 47: return b == 0 ? 0 : a / b;
            default: return t1.data;
        }
    }
}
