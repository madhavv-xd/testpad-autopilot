class Result {
    static long power(int base, int exp) {
        if (exp < 0) return -1;
        if (exp == 0) return 1;
        long half = power(base, exp / 2);
        return (exp % 2 == 0) ? half * half : half * half * base;
    }
}
