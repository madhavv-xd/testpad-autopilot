import java.io.*;
import java.util.*;

class Main{
    static DataInputStream in = new DataInputStream(new BufferedInputStream(System.in, 1 << 16));

    static int nextInt() throws IOException {
        int ret = 0, b;
        do { b = in.read(); if (b == -1) return 0; } while (b != '-' && (b < '0' || b > '9'));
        boolean neg = false;
        if (b == '-') { neg = true; b = in.read(); }
        while (b >= '0' && b <= '9') { ret = ret * 10 + (b - '0'); b = in.read(); }
        return neg ? -ret : ret;
    }

    static int bound(int[] a, int k, boolean upper) {
        int lo = 0, hi = a.length;
        while (lo < hi) {
            int mid = (lo + hi) >>> 1;
            if (a[mid] < k || (upper && a[mid] == k)) lo = mid + 1; else hi = mid;
        }
        return lo;
    }

    public static void main(String[] args) throws IOException {
        StringBuilder out = new StringBuilder();
        int t = nextInt();
        while (t-- > 0) {
            int n = nextInt(), k = nextInt();
            int[] a = new int[n];
            for (int i = 0; i < n; i++) a[i] = nextInt();
            out.append(bound(a, k, true) - bound(a, k, false)).append('\n');
        }
        System.out.print(out);
    }
}
