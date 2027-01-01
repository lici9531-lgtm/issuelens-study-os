"""
IssueLens 研习手账 — Hot 100 算法题可视化精讲引擎
- 聚合 W01–W12 全量 92 项实际 Python 3 代码讲解 + 逐步执行动画帧
- 为每道题自动装配：力扣中文站原题跳转链接、2–3 道相似题目（支持站内直达 + 力扣外链）、高清原理图解配图
"""

from __future__ import annotations

import copy
import re
from typing import Any

# Exact LeetCode CN slugs for all Hot 100 + classic similar problems
LC_META: dict[str, tuple[str, str]] = {
    "1": ("两数之和", "two-sum"),
    "2": ("两数相加", "add-two-numbers"),
    "3": ("无重复字符的最长子串", "longest-substring-without-repeating-characters"),
    "5": ("最长回文子串", "longest-palindromic-substring"),
    "11": ("盛最多水的容器", "container-with-most-water"),
    "15": ("三数之和", "3sum"),
    "16": ("最接近的三数之和", "3sum-closest"),
    "17": ("电话号码的字母组合", "letter-combinations-of-a-phone-number"),
    "18": ("四数之和", "4sum"),
    "19": ("删除链表的倒数第 N 个结点", "remove-nth-node-from-end-of-list"),
    "20": ("有效的括号", "valid-parentheses"),
    "21": ("合并两个有序链表", "merge-two-sorted-lists"),
    "22": ("括号生成", "generate-parentheses"),
    "23": ("合并 K 个升序链表", "merge-k-sorted-lists"),
    "24": ("两两交换链表中的节点", "swap-nodes-in-pairs"),
    "25": ("K 个一组翻转链表", "reverse-nodes-in-k-group"),
    "26": ("删除有序数组中的重复项", "remove-duplicates-from-sorted-array"),
    "27": ("移除元素", "remove-element"),
    "31": ("下一个排列", "next-permutation"),
    "32": ("最长有效括号", "longest-valid-parentheses"),
    "33": ("搜索旋转排序数组", "search-in-rotated-sorted-array"),
    "34": ("在排序数组中查找元素的第一个和最后一个位置", "find-first-and-last-position-of-element-in-sorted-array"),
    "35": ("搜索插入位置", "search-insert-position"),
    "39": ("组合总和", "combination-sum"),
    "40": ("组合总和 II", "combination-sum-ii"),
    "41": ("缺失的第一个正数", "first-missing-positive"),
    "42": ("接雨水", "trapping-rain-water"),
    "45": ("跳跃游戏 II", "jump-game-ii"),
    "46": ("全排列", "permutations"),
    "47": ("全排列 II", "permutations-ii"),
    "48": ("旋转图像", "rotate-image"),
    "49": ("字母异位词分组", "group-anagrams"),
    "53": ("最大子数组和", "maximum-subarray"),
    "54": ("螺旋矩阵", "spiral-matrix"),
    "55": ("跳跃游戏", "jump-game"),
    "56": ("合并区间", "merge-intervals"),
    "57": ("插入区间", "insert-interval"),
    "59": ("螺旋矩阵 II", "spiral-matrix-ii"),
    "62": ("不同路径", "unique-paths"),
    "63": ("不同路径 II", "unique-paths-ii"),
    "64": ("最小路径和", "minimum-path-sum"),
    "70": ("爬楼梯", "climbing-stairs"),
    "72": ("编辑距离", "edit-distance"),
    "73": ("矩阵置零", "set-matrix-zeroes"),
    "74": ("搜索二维矩阵", "search-a-2d-matrix"),
    "76": ("最小覆盖子串", "minimum-window-substring"),
    "77": ("组合", "combinations"),
    "78": ("子集", "subsets"),
    "79": ("单词搜索", "word-search"),
    "81": ("搜索旋转排序数组 II", "search-in-rotated-sorted-array-ii"),
    "84": ("柱状图中最大的矩形", "largest-rectangle-in-histogram"),
    "90": ("子集 II", "subsets-ii"),
    "92": ("反转链表 II", "reverse-linked-list-ii"),
    "94": ("二叉树的中序遍历", "binary-tree-inorder-traversal"),
    "98": ("验证二叉搜索树", "validate-binary-search-tree"),
    "100": ("相同的树", "same-tree"),
    "101": ("对称二叉树", "symmetric-tree"),
    "102": ("二叉树的层序遍历", "binary-tree-level-order-traversal"),
    "103": ("二叉树的锯齿形层序遍历", "binary-tree-zigzag-level-order-traversal"),
    "104": ("二叉树的最大深度", "maximum-depth-of-binary-tree"),
    "105": ("从前序与中序遍历序列构造二叉树", "construct-binary-tree-from-preorder-and-inorder-traversal"),
    "106": ("从中序与后序遍历序列构造二叉树", "construct-binary-tree-from-inorder-and-postorder-traversal"),
    "108": ("将有序数组转换为二叉搜索树", "convert-sorted-array-to-binary-search-tree"),
    "111": ("二叉树的最小深度", "minimum-depth-of-binary-tree"),
    "112": ("路径总和", "path-sum"),
    "113": ("路径总和 II", "path-sum-ii"),
    "114": ("二叉树展开为链表", "flatten-binary-tree-to-linked-list"),
    "118": ("杨辉三角", "pascals-triangle"),
    "119": ("杨辉三角 II", "pascals-triangle-ii"),
    "120": ("三角形最小路径和", "triangle"),
    "121": ("买卖股票的最佳时机", "best-time-to-buy-and-sell-stock"),
    "122": ("买卖股票的最佳时机 II", "best-time-to-buy-and-sell-stock-ii"),
    "124": ("二叉树中的最大路径和", "binary-tree-maximum-path-sum"),
    "128": ("最长连续序列", "longest-consecutive-sequence"),
    "131": ("分割回文串", "palindrome-partitioning"),
    "138": ("随机链表的复制", "copy-list-with-random-pointer"),
    "139": ("单词拆分", "word-break"),
    "140": ("单词拆分 II", "word-break-ii"),
    "141": ("环形链表", "linked-list-cycle"),
    "142": ("环形链表 II", "linked-list-cycle-ii"),
    "143": ("重排链表", "reorder-list"),
    "144": ("二叉树的前序遍历", "binary-tree-preorder-traversal"),
    "145": ("二叉树的后序遍历", "binary-tree-postorder-traversal"),
    "146": ("LRU 缓存", "lru-cache"),
    "148": ("排序链表", "sort-list"),
    "152": ("乘积最大子数组", "maximum-product-subarray"),
    "153": ("寻找旋转排序数组中的最小值", "find-minimum-in-rotated-sorted-array"),
    "155": ("最小栈", "min-stack"),
    "160": ("相交链表", "intersection-of-two-linked-lists"),
    "167": ("两数之和 II - 输入有序数组", "two-sum-ii-input-array-is-sorted"),
    "189": ("轮转数组", "rotate-array"),
    "198": ("打家劫舍", "house-robber"),
    "199": ("二叉树的右视图", "binary-tree-right-side-view"),
    "200": ("岛屿数量", "number-of-islands"),
    "206": ("反转链表", "reverse-linked-list"),
    "207": ("课程表", "course-schedule"),
    "208": ("实现 Trie (前缀树)", "implement-trie-prefix-tree"),
    "209": ("长度最小的子数组", "minimum-size-subarray-sum"),
    "210": ("课程表 II", "course-schedule-ii"),
    "211": ("添加与搜索单词", "design-add-and-search-words-data-structure"),
    "213": ("打家劫舍 II", "house-robber-ii"),
    "215": ("数组中的第 K 个最大元素", "kth-largest-element-in-an-array"),
    "226": ("翻转二叉树", "invert-binary-tree"),
    "230": ("二叉搜索树中第 K 小的元素", "kth-smallest-element-in-a-bst"),
    "232": ("用栈实现队列", "implement-queue-using-stacks"),
    "234": ("回文链表", "palindrome-linked-list"),
    "235": ("二叉搜索树的最近公共祖先", "lowest-common-ancestor-of-a-binary-search-tree"),
    "236": ("二叉树的最近公共祖先", "lowest-common-ancestor-of-a-binary-tree"),
    "238": ("除自身以外数组的乘积", "product-of-array-except-self"),
    "239": ("滑动窗口最大值", "sliding-window-maximum"),
    "240": ("搜索二维矩阵 II", "search-a-2d-matrix-ii"),
    "242": ("有效的字母异位词", "valid-anagram"),
    "279": ("完全平方数", "perfect-squares"),
    "283": ("移动零", "move-zeroes"),
    "287": ("寻找重复数", "find-the-duplicate-number"),
    "300": ("最长递增子序列", "longest-increasing-subsequence"),
    "322": ("零钱兑换", "coin-change"),
    "337": ("打家劫舍 III", "house-robber-iii"),
    "347": ("前 K 个高频元素", "top-k-frequent-elements"),
    "394": ("字符串解码", "decode-string"),
    "416": ("分割等和子集", "partition-equal-subset-sum"),
    "435": ("无重叠区间", "non-overlapping-intervals"),
    "437": ("路径总和 III", "path-sum-iii"),
    "438": ("找到字符串中所有字母异位词", "find-all-anagrams-in-a-string"),
    "442": ("数组中重复的数据", "find-all-duplicates-in-an-array"),
    "445": ("两数相加 II", "add-two-numbers-ii"),
    "460": ("LFU 缓存", "lfu-cache"),
    "494": ("目标和", "target-sum"),
    "496": ("下一个更大元素 I", "next-greater-element-i"),
    "503": ("下一个更大元素 II", "next-greater-element-ii"),
    "516": ("最长回文子序列", "longest-palindromic-subsequence"),
    "518": ("零钱兑换 II", "coin-change-ii"),
    "523": ("连续的子数组和", "continuous-subarray-sum"),
    "543": ("二叉树的直径", "diameter-of-binary-tree"),
    "560": ("和为 K 的子数组", "subarray-sum-equals-k"),
    "567": ("字符串的排列", "permutation-in-string"),
    "583": ("两个字符串的删除操作", "delete-operation-for-two-strings"),
    "647": ("回文子串", "palindromic-substrings"),
    "674": ("最长连续递增序列", "longest-continuous-increasing-subsequence"),
    "692": ("前 K 个高频单词", "top-k-frequent-words"),
    "695": ("岛屿的最大面积", "max-area-of-island"),
    "704": ("二分查找", "binary-search"),
    "739": ("每日温度", "daily-temperatures"),
    "746": ("使用最小花费爬楼梯", "min-cost-climbing-stairs"),
    "763": ("划分字母区间", "partition-labels"),
    "904": ("水果成篮", "fruit-into-baskets"),
    "974": ("和可被 K 整除的子数组", "subarray-sums-divisible-by-k"),
    "994": ("腐烂的橘子", "rotting-oranges"),
    "1143": ("最长公共子序列", "longest-common-subsequence"),
}

# Curated similar-problem relationships: lc_num -> list of (similar_lc, short_reason)
SIMILAR_MAP: dict[str, list[tuple[str, str]]] = {
    "1": [("167", "有序数组版：改用对撞双指针 O(1) 空间"), ("15", "进阶：排序 + 固定一数 + 双指针去重"), ("560", "同款哈希查补数思想迁移到前缀和")],
    "49": [("242", "基础版：判断两个字符串是否互为异位词"), ("438", "进阶：滑动窗口找所有异位词起点"), ("1", "同款哈希分组映射")],
    "128": [("1", "哈希表 O(1) 查询"), ("674", "连续子数组版本（无需哈希，直接线性扫）"), ("200", "连通块计数思想")],
    "283": [("27", "同款快慢指针原地覆盖模板"), ("26", "快慢指针原地去重"), ("11", "双指针另一分支：对撞指针")],
    "11": [("42", "进阶必考：接雨水（双指针 / 单调栈）"), ("15", "同款对撞双指针收缩策略"), ("283", "快慢双指针基础")],
    "15": [("1", "两数之和基础"), ("16", "最接近的三数之和（同款排序+双指针）"), ("18", "四数之和（多一层循环+同样去重）")],
    "560": [("1", "哈希查 prefix - k 本质是两数之和"), ("974", "前缀和取模同余版"), ("523", "前缀和同余 + 长度>=2 约束")],
    "189": [("54", "数组下标原地变换"), ("48", "二维原地翻转（转置+行反转）"), ("238", "数组两趟遍历技巧")],
    "238": [("560", "前缀思想：前缀积 × 后缀积"), ("189", "O(1) 额外空间数组技巧"), ("53", "一维状态滚动技巧")],
    "3": [("438", "定长滑动窗口找异位词"), ("76", "困难进阶：最小覆盖子串"), ("904", "滑动窗口最多 K 种字符")],
    "438": [("567", "几乎同题：判断是否存在异位词子串"), ("3", "变长滑窗模板"), ("76", "进阶：带频次需求的最小覆盖子串")],
    "160": [("141", "同款链表双指针走环/走交叉技巧"), ("19", "链表双指针定位"), ("206", "链表基本指针操作")],
    "206": [("92", "进阶：区间 [left, right] 局部反转"), ("25", "困难高频：K 个一组翻转链表"), ("234", "应用：找中点 + 反转后半段")],
    "234": [("206", "子步骤：原地反转后半段链表"), ("143", "同套路：找中点 + 反转 + 交错合并"), ("141", "快慢指针找中点基础")],
    "21": [("23", "困难进阶：优先队列合并 K 个有序链表"), ("148", "应用：链表归并排序的核心子函数"), ("2", "双链表同步遍历")],
    "141": [("142", "进阶：推导数学公式找入环第一个节点"), ("287", "数组伪装成链表的 Floyd 判圈！"), ("160", "双指针链表经典")],
    "142": [("141", "基础：只判断是否存在环"), ("287", "同款快慢指针找环入口"), ("160", "链表相交双指针")],
    "19": [("24", "同款 Dummy 虚拟头节点防删头特判"), ("206", "链表指针重连"), ("160", "链表双指针")],
    "146": [("460", "困难进阶：LFU 最不经常使用缓存"), ("206", "双向链表节点摘除与头插基础"), ("155", "O(1) 辅助数据结构设计题")],
    "20": [("32", "困难进阶：最长有效括号"), ("22", "回溯生成合法括号"), ("155", "栈基础数据结构设计")],
    "155": [("232", "同款双栈设计数据结构"), ("20", "栈基础应用"), ("739", "进阶：单调栈")],
    "394": [("20", "括号匹配栈基础"), ("155", "辅助栈保存上下文状态"), ("739", "栈高频题")],
    "739": [("496", "同款单调栈：下一个更大元素 I"), ("503", "循环数组版单调栈（拉长两倍）"), ("42", "困难进阶：单调栈按行接雨水")],
    "239": [("739", "单调栈 vs 单调队列双雄"), ("3", "滑动窗口基础"), ("215", "堆解法对比 O(N log N) vs 单调队列 O(N)")],
    "215": [("347", "同款 heapq 小顶堆 Top-K 模板"), ("23", "heapq 合并 K 路有序流"), ("692", "Top-K 高频单词")],
    "347": [("215", "同款大小 K 小顶堆模板"), ("692", "加字典序比较的 Top-K 单词"), ("49", "频次统计 + 哈希分组")],
    "56": [("57", "插入新区间并合并"), ("435", "贪心排序区间：无重叠区间"), ("763", "区间合并思维解划分字母区间")],
    "42": [("11", "前置基础：盛最多水的容器"), ("84", "单调栈姐妹题：柱状图最大矩形"), ("739", "单调栈模板入门")],
    "94": [("144", "二叉树前序遍历"), ("145", "二叉树后序遍历"), ("230", "应用：BST 中序即有序序列")],
    "104": [("111", "注意陷阱：最小深度不能把单侧空当叶子"), ("543", "进阶：后序同时更新全局直径"), ("102", "BFS 层序也能求最大深度")],
    "226": [("101", "镜像对照：判断二叉树是否轴对称"), ("100", "判断两棵树是否完全相同"), ("104", "树形递归基础")],
    "101": [("100", "同构双指针递归：判断相同的树"), ("226", "翻转二叉树"), ("104", "递归基本功")],
    "543": [("104", "基础：求子树最大深度"), ("124", "困难进阶：二叉树最大路径和"), ("236", "后序自底向上汇总代表题")],
    "102": [("199", "层序每层取最后一个节点即右视图"), ("103", "锯齿形层序遍历"), ("104", "BFS 层数即最大深度")],
    "108": [("98", "BST 性质校验"), ("105", "同款区间分治构造二叉树"), ("230", "BST 中序有序性")],
    "199": [("102", "层序遍历直接变形"), ("103", "层序遍历另一高频变形"), ("104", "DFS 按深度记录最右节点")],
    "114": [("94", "前序/中序遍历变形"), ("206", "链表指针重连"), ("105", "树结构改造")],
    "2": [("445", "进阶：高位在前两数相加（用栈或反转）"), ("21", "同款 Dummy 头 + 双链表同步走"), ("19", "链表模拟基本功")],
    "98": [("230", "BST 中序递增性质直接应用"), ("108", "构造平衡 BST"), ("235", "利用 BST 大小关系 O(H) 找 LCA")],
    "230": [("98", "BST 中序严格递增校验"), ("94", "中序遍历迭代模板"), ("108", "BST 基础构造")],
    "105": [("106", "姐妹题：中序 + 后序构造二叉树"), ("108", "同款递归分治建树"), ("94", "前中序遍历关系")],
    "437": [("560", "核心同源：把数组前缀和+哈希搬到树上！"), ("112", "简化版：根到叶子路径总和"), ("113", "回溯收集所有根到叶路径")],
    "236": [("235", "简化版：BST 最近公共祖先"), ("543", "同款后序自底向上汇总"), ("124", "树形后序返回值进阶")],
    "35": [("704", "标准二分查找"), ("34", "同一套 lower_bound 模板求左右边界"), ("74", "二维展开一维二分")],
    "74": [("240", "进阶：行有序+列有序改用右上角 Z 字搜索"), ("35", "标准一维二分模板"), ("33", "旋转数组二分")],
    "34": [("35", "核心就是两次 lower_bound"), ("704", "基础二分"), ("33", "二分条件变形")],
    "33": [("153", "姐妹题：找旋转数组最小值"), ("81", "含重复元素版（退化处理）"), ("34", "二分边界基础")],
    "153": [("33", "姐妹题：在旋转数组里搜目标值"), ("81", "旋转数组含重复"), ("35", "红蓝分界二分思维")],
    "46": [("47", "进阶：含重复元素全排列（排序+同层去重）"), ("78", "子集（用 start 控序不用 used）"), ("39", "组合总和")],
    "78": [("90", "进阶：含重复元素子集（i > start 剪枝）"), ("77", "定长组合"), ("46", "排列 vs 子集模板对照")],
    "17": [("78", "经典多叉树回溯遍历"), ("22", "带剪枝条件的字符串回溯"), ("46", "回溯基础框架")],
    "39": [("40", "进阶：每个数只能用一次+同层去重"), ("78", "同款 start 索引控序"), ("322", "对比：只问最少个数改用 DP，问所有方案用回溯")],
    "22": [("20", "有效括号判定规则"), ("17", "字符串路径回溯"), ("39", "带约束剪枝的回溯")],
    "79": [("200", "同款网格四方向 DFS + 标记访问"), ("208", "多单词搜索时用 Trie 剪枝"), ("46", "回溯撤销现场")],
    "131": [("5", "子问题：回文串判定/预处理"), ("78", "分割点等价于选子集"), ("39", "组合型回溯")],
    "24": [("25", "困难进阶：K 个一组翻转链表"), ("206", "反转链表基础"), ("19", "Dummy 虚拟头防边界")],
    "138": [("206", "链表结构操作"), ("146", "哈希表映射链表节点"), ("21", "链表构建基本功")],
    "121": [("122", "进阶：可多次买卖（贪心赚所有上升段）"), ("53", "差分后本质等价于最大子数组和"), ("55", "贪心维护最值")],
    "55": [("45", "进阶：求最少跳跃次数（维护当前步边界）"), ("763", "同款维护最远覆盖右边界"), ("121", "单趟贪心")],
    "45": [("55", "前置：判断能否到达终点"), ("763", "同款区间最远边界贪心"), ("56", "区间合并思维")],
    "763": [("55", "同款维护当前段最远右边界"), ("56", "区间合并也可解本题"), ("435", "区间贪心")],
    "70": [("746", "进阶：带花费的最小爬楼梯"), ("198", "相邻状态转移 DP"), ("322", "进阶：步长可变变完全背包")],
    "118": [("119", "空间压缩版：只保留 O(k) 一行"), ("62", "二维递推基础"), ("70", "线性递推入门")],
    "198": [("213", "进阶：环形房屋（拆成两段线性打家劫舍）"), ("337", "树形 DP 版打家劫舍"), ("70", "一维线性 DP 入门")],
    "53": [("152", "进阶：乘积最大子数组（同时维护最大/最小）"), ("121", "买卖股票本质关联"), ("300", "经典线性 DP")],
    "322": [("518", "姐妹题：求凑出金额的组合方案数"), ("279", "几乎同题：完全平方数（硬币换成平方数）"), ("416", "0-1 背包 vs 完全背包遍历顺序对照")],
    "300": [("674", "简化版：要求连续递增"), ("1143", "二维序列 DP：最长公共子序列"), ("53", "一维 DP 状态定义对照")],
    "139": [("140", "进阶：输出所有拆分方案（记忆化回溯）"), ("322", "同款完全背包排列思想"), ("416", "背包 DP 系列")],
    "416": [("494", "同款 0-1 背包转化：目标和"), ("322", "对比完全背包正序 vs 本题倒序"), ("279", "背包模型巩固")],
    "152": [("53", "前置：和最大子数组"), ("198", "线性滚动状态 DP"), ("300", "一维 DP")],
    "279": [("322", "完全同款：硬币面值换成 1,4,9..."), ("518", "完全背包计数"), ("416", "0-1 背包对比")],
    "62": [("63", "进阶：网格中带障碍物"), ("64", "进阶：网格带权求最小路径和"), ("118", "二维递推基础")],
    "64": [("62", "前置：无权网格路径计数"), ("120", "三角形最小路径和"), ("72", "二维 DP 进阶")],
    "1143": [("72", "困难进阶：编辑距离（增删改三转移）"), ("583", "变形：两个字符串的删除操作"), ("300", "一维 vs 二维子序列 DP")],
    "72": [("1143", "前置基础：最长公共子序列"), ("583", "简化版：只允许删除操作"), ("64", "同款二维表上/左/左上转移")],
    "5": [("647", "同款中心扩展法：统计回文子串总数"), ("516", "区间 DP：最长回文子序列"), ("131", "回文预处理 + 回溯分割")],
    "494": [("416", "同源转化：0-1 背包计数（正数子集和）"), ("322", "背包最值 vs 本题背包方案数"), ("39", "小规模也可用记忆化搜索")],
    "200": [("695", "姐妹题：求岛屿最大面积"), ("994", "网格多源 BFS 对比"), ("79", "网格四方向 DFS 回溯")],
    "994": [("200", "单源 DFS/BFS vs 本题多源齐入队 BFS"), ("102", "BFS 按层锁 sz = len(q) 模板"), ("207", "图论 BFS 队列模板")],
    "207": [("210", "姐妹题：输出一种合法的修课顺序"), ("994", "图论 BFS 队列模板"), ("200", "图论连通性基础")],
    "208": [("211", "进阶：支持通配符 . 的 Trie 搜索"), ("79", "Trie 剪枝加速网格单词搜索"), ("49", "字符串前缀与哈希对比")],
    "73": [("54", "矩阵原地技巧系列"), ("48", "矩阵原地旋转"), ("283", "O(1) 空间原地标记思维")],
    "54": [("59", "姐妹题：按螺旋顺序生成矩阵 II"), ("48", "矩阵下标旋转"), ("73", "矩阵模拟")],
    "48": [("54", "矩阵模拟系列"), ("189", "一维翻转 vs 二维转置+行反转"), ("73", "O(1) 原地矩阵修改")],
    "240": [("74", "前置：全局严格有序矩阵二分"), ("11", "同款每步排除一行/一列的双指针排除思维"), ("35", "二分基础")],
    "25": [("206", "子步骤：反转一段链表"), ("24", "简化版：k=2 两两交换"), ("92", "反转指定区间链表")],
    "148": [("21", "子步骤：合并两个有序链表"), ("23", "合并 K 个有序链表"), ("234", "快慢指针找链表中点")],
    "23": [("21", "合并两个有序链表"), ("215", "同款 Python heapq 堆技巧"), ("148", "链表归并排序")],
    "41": [("442", "同款原地哈希：把数值 x 放到下标 x-1"), ("287", "数组下标映射技巧"), ("128", "对比 O(N) 空间哈希集解法")],
    "76": [("3", "基础变长滑动窗口"), ("438", "定长滑动窗口频次匹配"), ("209", "同款滑窗求最短满足条件子数组")],
    "31": [("46", "全排列字典序的下一个状态"), ("189", "子步骤：原地双指针反转后缀"), ("15", "数组有序性双指针")],
}


def _extract_lc_nums(problem_id: str) -> list[str]:
    """Extract LeetCode problem number(s) from a Hot 100 problem ID."""
    # e.g., "W01-1 两数之和" -> ["1"], "W02-141/142 环形链表 I/II" -> ["141", "142"]
    # "W10-二刷前 9 周标红错题 + 补 25 K 个一组翻转链表" -> ["25"]
    after_week = re.sub(r"^W\d+-", "", problem_id.strip())
    m = re.match(r"^(\d+)(?:/(\d+))?", after_week)
    if m:
        return [x for x in m.groups() if x]
    if "25" in after_week and "链表" in after_week:
        return ["25"]
    return []


def _pick_diagram(problem_id: str, lc_nums: list[str]) -> dict[str, str]:
    primary = lc_nums[0] if lc_nums else ""
    if primary in ("1", "49"):
        return {
            "type": "desktop",
            "path": "每日学习笔记/W01/Day01-2026-12-07/assets/03-two-sum-hashmap.png",
            "caption": "哈希表 O(1) 查补数与分组映射原理图解",
        }
    if primary in ("128", "283"):
        return {
            "type": "desktop",
            "path": "每日学习笔记/W01/Day02-2026-12-08/assets/03-lc128-lc283.png",
            "caption": "LC 128 连续序列起点判定 & LC 283 快慢指针原地移动零图解",
        }
    if primary in ("11", "15"):
        return {
            "type": "desktop",
            "path": "每日学习笔记/W01/Day03-2026-12-09/assets/02-lc11-lc15-two-pointers.png",
            "caption": "对撞双指针收缩不变量与三数之和两层去重图解",
        }
    if primary in ("560", "189", "238"):
        return {
            "type": "desktop",
            "path": "每日学习笔记/W01/Day04-2026-12-10/assets/01-prefix-sum-and-array.png",
            "caption": "前缀和 + 哈希表（LC 560）与数组两趟滚雪球技巧图解",
        }
    if problem_id.startswith(("W02-", "W03-")) or primary in ("25", "148", "23", "76", "41", "31", "24", "138"):
        return {
            "type": "static",
            "path": "./assets/studio_figs/algo-window-stack-lru.webp",
            "caption": "高频线性结构图解：滑动窗口、双向链表/LRU、单调栈与 Top-K 小顶堆",
        }
    if problem_id.startswith(("W04-", "W05-")):
        return {
            "type": "static",
            "path": "./assets/studio_figs/algo-tree-bst-binary.webp",
            "caption": "树形递归（DFS/BFS/BST/LCA）与统一二分查找不死循环模板图解",
        }
    return {
        "type": "static",
        "path": "./assets/studio_figs/algo-backtrack-dp-graph.webp",
        "caption": "进阶算法图解：回溯决策树去重、动态规划状态表与图论 BFS/拓扑排序",
    }


def _load_all_guides() -> dict[str, dict[str, Any]]:
    from hot100_guides_p1 import HOT100_GUIDES_P1
    from hot100_guides_p2 import HOT100_GUIDES_P2

    merged: dict[str, dict[str, Any]] = {}
    merged.update(HOT100_GUIDES_P1)
    merged.update(HOT100_GUIDES_P2)
    return merged


def build_lc_to_local_id_map(hot100_weeks: list[dict[str, Any]]) -> dict[str, str]:
    mapping: dict[str, str] = {}
    for w in hot100_weeks:
        for p in w.get("problems", []):
            pid = p.get("id", "")
            for num in _extract_lc_nums(pid):
                mapping.setdefault(num, pid)
    return mapping


def get_hot100_guide(problem_id: str, hot100_weeks: list[dict[str, Any]] | None = None) -> dict[str, Any] | None:
    guides = _load_all_guides()
    raw = guides.get(problem_id)
    if not raw:
        return None
    g = copy.deepcopy(raw)
    g["id"] = problem_id

    lc_nums = _extract_lc_nums(problem_id)
    # 1. Official LeetCode CN problem link(s)
    links: list[dict[str, str]] = []
    for num in lc_nums:
        if num in LC_META:
            zh_title, slug = LC_META[num]
            links.append({
                "lc": f"LC {num}",
                "title": zh_title,
                "url": f"https://leetcode.cn/problems/{slug}/",
            })
    if not links:
        # Timed-mock / summary entries link to LeetCode Hot 100 study plan
        links.append({
            "lc": "Hot 100",
            "title": "力扣热题 100 题单",
            "url": "https://leetcode.cn/studyplan/top-100-liked/",
        })
    g["leetcodeLinks"] = links

    # 2. Similar problems (with both local Hot 100 jump when available + external LeetCode CN link)
    lc_to_local = build_lc_to_local_id_map(hot100_weeks or [])
    primary_lc = lc_nums[0] if lc_nums else ""
    sim_specs = SIMILAR_MAP.get(primary_lc)
    if not sim_specs:
        # Fallback for timed mock entries (W11-W12): point to top high-freq hand-coding classics
        sim_specs = [
            ("146", "面试手撕频率最高：HashMap + 双向链表 LRU"),
            ("206", "链表基本功必考：三指针原地反转"),
            ("3", "滑动窗口最经典模板：无重复最长子串"),
            ("200", "图论搜索高频：网格 DFS 岛屿数量"),
        ]
    similar: list[dict[str, Any]] = []
    for sim_lc, reason in sim_specs:
        if sim_lc in LC_META:
            zh_title, slug = LC_META[sim_lc]
            local_id = lc_to_local.get(sim_lc)
            if local_id == problem_id:
                local_id = None
            similar.append({
                "lc": f"LC {sim_lc}",
                "title": zh_title,
                "reason": reason,
                "url": f"https://leetcode.cn/problems/{slug}/",
                "localId": local_id,
            })
    g["similarProblems"] = similar

    # 3. Matched HD diagram (with content-hash ?v= cache busting for static assets)
    if not g.get("diagram"):
        g["diagram"] = _pick_diagram(problem_id, lc_nums)
    if g.get("diagram", {}).get("type") == "static" and g["diagram"].get("path"):
        from knowledge_content import version_static_asset_path
        g["diagram"]["path"] = version_static_asset_path(g["diagram"]["path"])

    return g
