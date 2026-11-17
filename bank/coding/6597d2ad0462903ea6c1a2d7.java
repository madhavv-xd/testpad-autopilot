class Result{
    static boolean isUniqueChars(String str){
        java.util.HashSet<Character> seen = new java.util.HashSet<>();
        for (int i = 0; i < str.length(); i++) {
            if (!seen.add(str.charAt(i))) return false;
        }
        return true;
    }
}
