class Result {
    static void countFrequency(String str) {
        int[] count = new int[256];
        for (int i = 0; i < str.length(); i++) count[str.charAt(i) & 0xFF]++;
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < str.length(); i++) {
            char c = str.charAt(i);
            if (count[c & 0xFF] > 0) {
                if (sb.length() > 0) sb.append(' ');
                sb.append(c).append(count[c & 0xFF]);
                count[c & 0xFF] = 0;
            }
        }
        System.out.print(sb);
    }
}
