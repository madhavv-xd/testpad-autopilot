class Result {
    static String itoa(int num) {
        if (num < 0) return "-" + itoa(-num);
        if (num < 10) return String.valueOf((char) ('0' + num));
        return itoa(num / 10) + (char) ('0' + num % 10);
    }

    static int atoi(String str) {
        str = str.replace("\"", "").trim();
        if (str.startsWith("-")) return -atoiRec(str.substring(1), 0, 0);
        if (str.startsWith("+")) str = str.substring(1);
        return atoiRec(str, 0, 0);
    }

    private static int atoiRec(String s, int i, int acc) {
        if (i == s.length() || s.charAt(i) < '0' || s.charAt(i) > '9') return acc;
        return atoiRec(s, i + 1, acc * 10 + (s.charAt(i) - '0'));
    }
}
