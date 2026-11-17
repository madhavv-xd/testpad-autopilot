int evenDigits(int n)
{
    if (n < 0) return -evenDigits(-n);
    if (n == 0) return 0;
    int d = n % 10;
    int rest = evenDigits(n / 10);
    return (d % 2 == 0) ? rest * 10 + d : rest;
}
