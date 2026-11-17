class Result{
    static int number_of_edges(int n){
        // walk backwards from n: dividing by 3 whenever possible is never worse
        int edges = 0;
        while (n > 1) {
            if (n % 3 == 0) n /= 3; else n--;
            edges++;
        }
        return edges;
    }
}
