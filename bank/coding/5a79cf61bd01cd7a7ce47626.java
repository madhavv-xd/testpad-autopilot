class Result {
    private static final String[] ONES = {"", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine",
            "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen"};
    private static final String[] TENS = {"", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"};

    private static String twoDigits(int n) {
        if (n < 20) return ONES[n];
        return n % 10 == 0 ? TENS[n / 10] : TENS[n / 10] + " " + ONES[n % 10];
    }

    static void intToWord(int n) {
        if (n == 0) {
            System.out.print("zero");
            return;
        }
        StringBuilder sb = new StringBuilder();
        int lakhs = n / 100000, thousands = (n / 1000) % 100, hundreds = (n / 100) % 10, rest = n % 100;
        if (lakhs > 0) sb.append(twoDigits(lakhs)).append(lakhs == 1 ? " lakh " : " lakhs ");
        if (thousands > 0) sb.append(twoDigits(thousands)).append(" thousand ");
        if (hundreds > 0) sb.append(ONES[hundreds]).append(" hundred ");
        if (rest > 0) sb.append(twoDigits(rest));
        System.out.print(sb.toString().trim());
    }
}
