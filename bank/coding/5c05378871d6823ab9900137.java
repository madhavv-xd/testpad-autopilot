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

    static int[] parent;

    static int find(int x) {
        while (parent[x] != x) {
            parent[x] = parent[parent[x]];
            x = parent[x];
        }
        return x;
    }

    public static void main(String[] args) throws IOException {
        int v = nextInt(), e = nextInt();
        int[][] edges = new int[e][2];
        int maxV = v;
        for (int i = 0; i < e; i++) {
            edges[i][0] = nextInt();
            edges[i][1] = nextInt();
            maxV = Math.max(maxV, Math.max(edges[i][0], edges[i][1]) + 1);
        }
        parent = new int[maxV];
        for (int i = 0; i < maxV; i++) parent[i] = i;
        boolean cycle = false;
        for (int[] ed : edges) {
            int a = find(ed[0]), b = find(ed[1]);
            if (a == b) {
                cycle = true;
                break;
            }
            parent[a] = b;
        }
        System.out.println(cycle ? "Yes" : "No");
    }
}
