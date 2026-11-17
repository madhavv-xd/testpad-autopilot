import java.util.Scanner;

class Main{
    static void factors(long n, long d) {
        if (n == 1) return;
        if (d * d > n) {
            System.out.println(n);
            return;
        }
        if (n % d == 0) {
            System.out.println(d);
            factors(n / d, d);
        } else {
            factors(n, d == 2 ? 3 : d + 2);
        }
    }

    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        long n = sc.nextLong();
        factors(n, 2);
    }
}
