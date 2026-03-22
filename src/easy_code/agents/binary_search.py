from typing import List, TypeVar

T = TypeVar('T')


def binary_search(sorted_arr: List[T], target: T) -> int:
    """
    标准二分查找算法，在有序列表中查找目标值。
    
    Args:
        sorted_arr: 已经排好序的列表，元素类型需要支持比较操作
        target: 需要查找的目标值
        
    Returns:
        目标值在列表中的索引，如果不存在则返回 -1
    """
    left = 0
    right = len(sorted_arr) - 1
    
    while left <= right:
        mid = (left + right) // 2
        if sorted_arr[mid] == target:
            return mid
        elif sorted_arr[mid] < target:
            left = mid + 1
        else:
            right = mid - 1
            
    return -1


if __name__ == '__main__':
    # 测试用例1：目标存在于数组中
    test_arr1 = [1, 3, 5, 7, 9, 11, 13]
    target1 = 7
    result1 = binary_search(test_arr1, target1)
    print(f"Test 1 - Looking for {target1} in {test_arr1}")
    print(f"Result: {result1}, Expected: 3\n")
    
    # 测试用例2：目标不存在
    test_arr2 = [2, 4, 6, 8, 10]
    target2 = 5
    result2 = binary_search(test_arr2, target2)
    print(f"Test 2 - Looking for {target2} in {test_arr2}")
    print(f"Result: {result2}, Expected: -1\n")
    
    # 测试用例3：空数组
    test_arr3 = []
    target3 = 1
    result3 = binary_search(test_arr3, target3)
    print(f"Test 3 - Looking for {target3} in {test_arr3}")
    print(f"Result: {result3}, Expected: -1\n")
    
    # 测试用例4：单个元素存在
    test_arr4 = [5]
    target4 = 5
    result4 = binary_search(test_arr4, target4)
    print(f"Test 4 - Looking for {target4} in {test_arr4}")
    print(f"Result: {result4}, Expected: 0\n")
    
    # 测试用例5：字符串查找
    test_arr5 = ["apple", "banana", "cherry", "date", "grape"]
    target5 = "cherry"
    result5 = binary_search(test_arr5, target5)
    print(f"Test 5 - Looking for '{target5}' in {test_arr5}")
    print(f"Result: {result5}, Expected: 2")
