class Solution {
    public void SegregateEvenandOddNumbers(int[] arr) {
        int left = 0, right = arr.length - 1;
        while (left < right) {
            if (arr[left] % 2 == 0) left++;
            else if (arr[right] % 2 != 0) right--;
            else {
                int t = arr[left]; arr[left] = arr[right]; arr[right] = t;
                left++; right--;
            }
        }
    }
}
