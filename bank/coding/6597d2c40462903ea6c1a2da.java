class Result {
    static int firstUniqueChar(String str) {
        int[] count = new int[256];
        for (int i = 0; i < str.length(); i++) count[str.charAt(i) & 0xFF]++;
        for (int i = 0; i < str.length(); i++) {
            if (count[str.charAt(i) & 0xFF] == 1) return i;
        }
        return -1;
    }
}
