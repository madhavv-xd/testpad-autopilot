import java.io.*;
import java.util.*;

class Main{
    public static void main(String[] args) throws IOException {
        DataInputStream in = new DataInputStream(new BufferedInputStream(System.in, 1 << 16));
        StringBuilder out = new StringBuilder();
        int t = nextInt(in);
        while (t-- > 0) {
            int n = nextInt(in);
            int k = nextInt(in);
            int[] a = new int[n];
            for (int i = 0; i < n; i++) a[i] = nextInt(in);
            int lo = 0, hi = n - 1, ans = -1;
            while (lo <= hi) {
                int mid = lo + (hi - lo) / 2;
                if (a[mid] >= k) {
                    if (a[mid] == k) ans = mid;
                    hi = mid - 1;
                } else {
                    lo = mid + 1;
                }
            }
            out.append(ans).append('\n');
        }
        System.out.print(out);
    }

    static int nextInt(DataInputStream in) throws IOException {
        int ret = 0, b;
        do { b = in.read(); if (b == -1) return 0; } while (b != '-' && (b < '0' || b > '9'));
        boolean neg = false;
        if (b == '-') { neg = true; b = in.read(); }
        while (b >= '0' && b <= '9') { ret = ret * 10 + (b - '0'); b = in.read(); }
        return neg ? -ret : ret;
    }
}
