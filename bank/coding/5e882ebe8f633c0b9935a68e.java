class Solve
{
    void generateAllStrings(int n, int i, char currStr[], ArrayList<String> strs){
        if (i == n) {
            strs.add(new String(currStr));
            return;
        }
        currStr[i] = '0';
        generateAllStrings(n, i + 1, currStr, strs);
        currStr[i] = '1';
        generateAllStrings(n, i + 1, currStr, strs);
    }
}
