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

    static int rotationCount(int[] a, int n) {
        for (int i = 1; i < n; i++) if (a[i] < a[i - 1]) return i;
        return -1;
    }

    public static void main(String[] args) throws IOException {
        StringBuilder out = new StringBuilder();
        int t = nextInt();
        while (t-- > 0) {
            int n = nextInt();
            int[] a = new int[n];
            for (int i = 0; i < n; i++) a[i] = nextInt();
            out.append(rotationCount(a, n)).append('\n');
        }
        System.out.print(out);
    }
}
