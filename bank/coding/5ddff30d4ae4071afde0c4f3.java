void BFS(int v)
{
    int size = Math.max(V, v + 1);
    for (int key : adjVertices.keySet()) size = Math.max(size, key + 1);
    for (List<Integer> list : adjVertices.values()) for (int w : list) size = Math.max(size, w + 1);
    boolean[] visited = new boolean[size];
    ArrayDeque<Integer> q = new ArrayDeque<>();
    StringBuilder sb = new StringBuilder();
    visited[v] = true;
    q.add(v);
    while (!q.isEmpty()) {
        int u = q.poll();
        if (sb.length() > 0) sb.append(' ');
        sb.append(u);
        for (int w : adjVertices.getOrDefault(u, Collections.emptyList())) {
            if (!visited[w]) {
                visited[w] = true;
                q.add(w);
            }
        }
    }
    System.out.print(sb);
}
