class Solve {
    private void build(char[] chars, boolean[] used, StringBuilder cur, ArrayList<String> out) {
        if (cur.length() == chars.length) {
            out.add(cur.toString());
            return;
        }
        for (int i = 0; i < chars.length; i++) {
            if (used[i]) continue;
            used[i] = true;
            cur.append(chars[i]);
            build(chars, used, cur, out);
            cur.deleteCharAt(cur.length() - 1);
            used[i] = false;
        }
    }

    ArrayList<String> permute(String str) {
        ArrayList<String> out = new ArrayList<>();
        build(str.toCharArray(), new boolean[str.length()], new StringBuilder(), out);
        return out;
    }
}
