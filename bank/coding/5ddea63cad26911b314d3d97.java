private StringBuilder dfsOut;

void DFSUtil(int v, boolean visited[])
{
    visited[v] = true;
    if (dfsOut.length() > 0) dfsOut.append(' ');
    dfsOut.append(v);
    for (int w : adjVertices.getOrDefault(v, Collections.emptyList())) {
        if (w >= 0 && w < visited.length && !visited[w]) DFSUtil(w, visited);
    }
}

void DFS(int v)
{
    int size = adjVertices.size();
    for (int key : adjVertices.keySet()) size = Math.max(size, key + 1);
    for (List<Integer> list : adjVertices.values()) for (int w : list) size = Math.max(size, w + 1);
    size = Math.max(size, v + 1);
    dfsOut = new StringBuilder();
    DFSUtil(v, new boolean[size]);
    System.out.print(dfsOut);
}
