class Result
{
    static int longestCommonSubsequence(String str1, String str2){
        int n = str1.length(), m = str2.length();
        int[] prev = new int[m + 1], cur = new int[m + 1];
        for (int i = 1; i <= n; i++) {
            char c = str1.charAt(i - 1);
            for (int j = 1; j <= m; j++) {
                cur[j] = (c == str2.charAt(j - 1)) ? prev[j - 1] + 1 : Math.max(prev[j], cur[j - 1]);
            }
            int[] t = prev; prev = cur; cur = t;
        }
        return prev[m];
    }
}
