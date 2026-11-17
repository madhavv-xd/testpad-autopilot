static String strcatCode(String a, String b) {
    StringBuilder sb = new StringBuilder(a.length() + b.length());
    for (int i = 0; i < a.length(); i++) sb.append(a.charAt(i));
    for (int i = 0; i < b.length(); i++) sb.append(b.charAt(i));
    return sb.toString();
}
