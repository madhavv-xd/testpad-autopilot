class Result {
    static int isRotation(String str1, String str2) {
        if (str1.length() != str2.length()) return 0;
        return (str1 + str1).contains(str2) ? 1 : 0;
    }
}
