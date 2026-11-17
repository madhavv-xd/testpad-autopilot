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

    public static void main(String[] args) throws IOException {
        int v = nextInt(), e = nextInt();
        List<List<Integer>> adj = new ArrayList<>();
        for (int i = 0; i < 100; i++) adj.add(new ArrayList<>());
        for (int i = 0; i < e; i++) {
            int a = nextInt(), b = nextInt();
            adj.get(a).add(b);
        }
        int src = nextInt(), dest = nextInt();
        boolean[] seen = new boolean[100];
        ArrayDeque<Integer> q = new ArrayDeque<>();
        q.add(src);
        seen[src] = true;
        while (!q.isEmpty()) {
            int u = q.poll();
            for (int w : adj.get(u)) {
                if (!seen[w]) {
                    seen[w] = true;
                    q.add(w);
                }
            }
        }
        System.out.println(seen[dest] ? "YES" : "NO");
    }
}
