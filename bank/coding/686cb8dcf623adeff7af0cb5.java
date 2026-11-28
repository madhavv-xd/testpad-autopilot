import java.math.BigInteger;
import java.util.*;

class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        long[] a = new long[n];
        for (int i = 0; i < n; i++) a[i] = sc.nextLong();
        BigInteger[] suffixProduct = new BigInteger[n + 1];
        suffixProduct[n] = BigInteger.ONE;
        for (int i = n - 1; i >= 0; i--) suffixProduct[i] = suffixProduct[i + 1].multiply(BigInteger.valueOf(a[i]));
        List<String> found = new ArrayList<>();
        long left = 0;
        for (int i = 0; i < n - 1; i++) {
            left += a[i];
            if (BigInteger.valueOf(left).equals(suffixProduct[i + 1])) found.add(String.valueOf(i));
        }
        System.out.println(found.isEmpty() ? "-1" : String.join(" ", found));
    }
}
