"""Hot 100 interactive study guides — Part 1 (W01–W05, 47 problems)."""

from __future__ import annotations

HOT100_GUIDES_P1: dict[str, dict] = {
    # =========================================================================
    # W01: 哈希 / 双指针 / 前缀和 / 数组技巧 (9 problems)
    # =========================================================================
    "W01-1 两数之和": {
        "lc": "LC 1",
        "title": "两数之和",
        "difficulty": "简单",
        "pattern": "哈希表查补数",
        "intuition": "暴力两层循环每次都在重复找 target - x；把已经扫过的数和下标存进哈希表，遍历到当前数时 O(1) 反查补数即可一次遍历出答案。",
        "complexity": {"time": "O(N)", "space": "O(N)"},
        "code": (
            "def two_sum(nums: list[int], target: int) -> list[int]:\n"
            "    seen: dict[int, int] = {}\n"
            "    for i, x in enumerate(nums):\n"
            "        need = target - x\n"
            "        if need in seen:\n"
            "            return [seen[need], i]\n"
            "        seen[x] = i\n"
            "    return []"
        ),
        "lineNotes": [
            {"line": 2, "text": "seen 记录「数值 -> 下标」，边遍历边建表"},
            {"line": 4, "text": "计算当前元素 x 需要的补数 need"},
            {"line": 5, "text": "先查表再写入，天然避免同一个元素被用两次"},
            {"line": 7, "text": "未命中时登记当前元素，供后续元素配对"},
        ],
        "pitfalls": [
            "先全部写入哈希表再查，遇到 target=6, nums=[3, 3] 时容易把下标 0 覆盖成 1 或匹配到自身。",
            "返回的是下标而不是数值，且题目不保证数组有序，不能直接排序后返回原下标。",
        ],
        "anim": {
            "kind": "array_ptr",
            "title": "nums = [2, 7, 11, 15], target = 9",
            "steps": [
                {
                    "line": 2,
                    "desc": "初始化空哈希表 seen，准备从下标 0 开始扫描。",
                    "items": ["2", "7", "11", "15"],
                    "pointers": {"i": 0},
                    "highlight": [0],
                    "done": [],
                    "auxTitle": "哈希表 seen",
                    "auxItems": [],
                    "vars": {"target": 9, "i": 0},
                },
                {
                    "line": 4,
                    "desc": "i=0, x=2，补数 need = 9 - 2 = 7，不在 seen 中。",
                    "items": ["2", "7", "11", "15"],
                    "pointers": {"i": 0},
                    "highlight": [0],
                    "done": [],
                    "auxTitle": "哈希表 seen",
                    "auxItems": [],
                    "vars": {"i": 0, "x": 2, "need": 7},
                },
                {
                    "line": 7,
                    "desc": "将 2 -> 0 写入 seen，指针右移到 i=1。",
                    "items": ["2", "7", "11", "15"],
                    "pointers": {"i": 0},
                    "highlight": [0],
                    "done": [],
                    "auxTitle": "哈希表 seen",
                    "auxItems": ["2->0"],
                    "vars": {"i": 0, "seen[2]": 0},
                },
                {
                    "line": 5,
                    "desc": "i=1, x=7，补数 need = 9 - 7 = 2，命中 seen[2]=0！",
                    "items": ["2", "7", "11", "15"],
                    "pointers": {"i": 1},
                    "highlight": [0, 1],
                    "done": [0, 1],
                    "auxTitle": "哈希表 seen",
                    "auxItems": ["2->0"],
                    "vars": {"i": 1, "x": 7, "need": 2},
                },
                {
                    "line": 6,
                    "desc": "直接返回下标对 [0, 1]，一次遍历结束。",
                    "items": ["2", "7", "11", "15"],
                    "pointers": {"i": 1},
                    "highlight": [],
                    "done": [0, 1],
                    "auxTitle": "返回值",
                    "auxItems": ["[0, 1]"],
                    "vars": {"ans": "[0, 1]"},
                },
            ],
        },
    },
    "W01-49 字母异位词分组": {
        "lc": "LC 49",
        "title": "字母异位词分组",
        "difficulty": "中等",
        "pattern": "规范签名 + 哈希分组",
        "intuition": "异位词只是字符排列不同，每个字母的出现次数完全一样；把 26 维频次元组（或排序后的字符串）当作哈希键，就能把同类词直接归到同一桶里。",
        "complexity": {"time": "O(N·K)", "space": "O(N·K)"},
        "code": (
            "from collections import defaultdict\n"
            "\n"
            "def group_anagrams(strs: list[str]) -> list[list[str]]:\n"
            "    groups: dict[tuple[int, ...], list[str]] = defaultdict(list)\n"
            "    for word in strs:\n"
            "        cnt = [0] * 26\n"
            "        for ch in word:\n"
            "            cnt[ord(ch) - ord('a')] += 1\n"
            "        groups[tuple(cnt)].append(word)\n"
            "    return list(groups.values())"
        ),
        "lineNotes": [
            {"line": 4, "text": "用 defaultdict(list) 按字符频次签名分桶"},
            {"line": 6, "text": "定长 26 计数数组，避免 O(K log K) 排序开销"},
            {"line": 9, "text": "list 不可哈希，必须转成不可变的 tuple 作为 dict 的键"},
            {"line": 10, "text": "取出所有桶即得最终分组结果"},
        ],
        "pitfalls": [
            "直接拿 list 当 dict 键会报 TypeError: unhashable type: 'list'，必须转 tuple。",
            "若字符串里含大写字母或 Unicode 字符，26 维数组会越界，面试需先确认仅含小写英文字母，否则退回 sorted(word)。",
        ],
        "anim": {
            "kind": "array_ptr",
            "title": 'strs = ["eat", "tea", "tan", "ate"]',
            "steps": [
                {
                    "line": 5,
                    "desc": '读取 "eat"，统计频次得到签名 a1e1t1，新建分组。',
                    "items": ["eat", "tea", "tan", "ate"],
                    "pointers": {"i": 0},
                    "highlight": [0],
                    "done": [],
                    "auxTitle": "哈希分组 groups",
                    "auxItems": ["a1e1t1: [eat]"],
                    "vars": {"word": "eat", "key": "a1e1t1"},
                },
                {
                    "line": 9,
                    "desc": '读取 "tea"，签名同样是 a1e1t1，追加到第一组。',
                    "items": ["eat", "tea", "tan", "ate"],
                    "pointers": {"i": 1},
                    "highlight": [1],
                    "done": [0],
                    "auxTitle": "哈希分组 groups",
                    "auxItems": ["a1e1t1: [eat, tea]"],
                    "vars": {"word": "tea", "key": "a1e1t1"},
                },
                {
                    "line": 9,
                    "desc": '读取 "tan"，签名为 a1n1t1，新开第二个分组。',
                    "items": ["eat", "tea", "tan", "ate"],
                    "pointers": {"i": 2},
                    "highlight": [2],
                    "done": [0, 1],
                    "auxTitle": "哈希分组 groups",
                    "auxItems": ["a1e1t1: [eat, tea]", "a1n1t1: [tan]"],
                    "vars": {"word": "tan", "key": "a1n1t1"},
                },
                {
                    "line": 10,
                    "desc": '读取 "ate" 归入 a1e1t1，最终返回 2 个分组。',
                    "items": ["eat", "tea", "tan", "ate"],
                    "pointers": {"i": 3},
                    "highlight": [3],
                    "done": [0, 1, 2, 3],
                    "auxTitle": "哈希分组 groups",
                    "auxItems": ["[eat, tea, ate]", "[tan]"],
                    "vars": {"groups": 2},
                },
            ],
        },
    },
    "W01-128 最长连续序列": {
        "lc": "LC 128",
        "title": "最长连续序列",
        "difficulty": "中等",
        "pattern": "哈希集合 + 只从起点扩展",
        "intuition": "把所有数放进集合去重后，只对「前驱 x-1 不存在」的数向右连续探测 x+1, x+2…；每个数最多被内层 while 访问一次，总时间严格 O(N)。",
        "complexity": {"time": "O(N)", "space": "O(N)"},
        "code": (
            "def longest_consecutive(nums: list[int]) -> int:\n"
            "    s = set(nums)\n"
            "    best = 0\n"
            "    for x in s:\n"
            "        if x - 1 not in s:\n"
            "            cur = x\n"
            "            while cur + 1 in s:\n"
            "                cur += 1\n"
            "            best = max(best, cur - x + 1)\n"
            "    return best"
        ),
        "lineNotes": [
            {"line": 2, "text": "转 set 既能 O(1) 查存在性，也能去重避免重复起跑"},
            {"line": 4, "text": "遍历去重后的集合 s，而非原数组 nums（防大量重复元素退化）"},
            {"line": 5, "text": "核心剪枝：只有 x-1 不在集合中，x 才是某段连续序列的起点"},
            {"line": 7, "text": "从起点一路向右扩，更新最长长度 cur - x + 1"},
        ],
        "pitfalls": [
            "遍历原数组 nums 而不是集合 s，遇到大量重复的起点元素会让时间复杂度退化到 O(N²)。",
            "空数组 nums=[] 时循环不执行，best 需初始化为 0 而不是 1。",
        ],
        "anim": {
            "kind": "array_ptr",
            "title": "nums = [100, 4, 200, 1, 3, 2]",
            "steps": [
                {
                    "line": 2,
                    "desc": "构建哈希集合 s = {1, 2, 3, 4, 100, 200}。",
                    "items": ["100", "4", "200", "1", "3", "2"],
                    "pointers": {"x": 0},
                    "highlight": [0],
                    "done": [],
                    "auxTitle": "集合 s",
                    "auxItems": ["1", "2", "3", "4", "100", "200"],
                    "vars": {"best": 0},
                },
                {
                    "line": 5,
                    "desc": "检查 100：99 不在 s 中，是起点，但 101 不在，长度=1。",
                    "items": ["100", "4", "200", "1", "3", "2"],
                    "pointers": {"x": 0},
                    "highlight": [0],
                    "done": [0],
                    "auxTitle": "当前连续段",
                    "auxItems": ["100"],
                    "vars": {"x": 100, "len": 1, "best": 1},
                },
                {
                    "line": 5,
                    "desc": "检查 4：前驱 3 在 s 中，不是起点，直接跳过！",
                    "items": ["100", "4", "200", "1", "3", "2"],
                    "pointers": {"x": 1},
                    "highlight": [1],
                    "done": [0],
                    "auxTitle": "剪枝跳过",
                    "auxItems": ["3 ∈ s -> skip 4"],
                    "vars": {"x": 4, "best": 1},
                },
                {
                    "line": 7,
                    "desc": "检查 1：前驱 0 不在 s 中，是起点！连续命中 2 -> 3 -> 4。",
                    "items": ["100", "4", "200", "1", "3", "2"],
                    "pointers": {"x": 3},
                    "highlight": [3, 5, 4, 1],
                    "done": [0, 3, 5, 4, 1],
                    "auxTitle": "当前连续段",
                    "auxItems": ["1", "2", "3", "4"],
                    "vars": {"x": 1, "cur": 4, "best": 4},
                },
                {
                    "line": 10,
                    "desc": "3、2 均非起点跳过，200 长度为 1，最终返回 best = 4。",
                    "items": ["100", "4", "200", "1", "3", "2"],
                    "pointers": {},
                    "highlight": [],
                    "done": [1, 3, 4, 5],
                    "auxTitle": "最长连续段",
                    "auxItems": ["1 -> 2 -> 3 -> 4"],
                    "vars": {"best": 4},
                },
            ],
        },
    },
    "W01-283 移动零": {
        "lc": "LC 283",
        "title": "移动零",
        "difficulty": "简单",
        "pattern": "快慢指针原地分区",
        "intuition": "慢指针 slow 维护「下一个非零元素该放的位置」，快指针 fast 扫遍数组，只要遇到非零就和 slow 交换并推进 slow，非零元素的相对顺序天然不变。",
        "complexity": {"time": "O(N)", "space": "O(1)"},
        "code": (
            "def move_zeroes(nums: list[int]) -> None:\n"
            "    slow = 0\n"
            "    for fast in range(len(nums)):\n"
            "        if nums[fast] != 0:\n"
            "            nums[slow], nums[fast] = nums[fast], nums[slow]\n"
            "            slow += 1"
        ),
        "lineNotes": [
            {"line": 2, "text": "循环不变量：[0, slow) 全是非零，[slow, fast) 全是 0"},
            {"line": 4, "text": "fast 遇到 0 直接跳过，遇到非零才触发交换"},
            {"line": 5, "text": "直接交换即可，省去第二趟末尾补 0 的循环"},
            {"line": 6, "text": "非零区右边界 slow 前进一步"},
        ],
        "pitfalls": [
            "若使用双向对撞指针把非零和末尾交换，会破坏非零元素的原有相对顺序。",
            "当开头连续都是非零元素时 slow==fast，可加 if slow != fast 减少无意义自交换。",
        ],
        "anim": {
            "kind": "array_ptr",
            "title": "nums = [0, 1, 0, 3, 12]",
            "steps": [
                {
                    "line": 3,
                    "desc": "fast=0 值为 0，跳过，slow 停留在 0。",
                    "items": ["0", "1", "0", "3", "12"],
                    "pointers": {"slow": 0, "fast": 0},
                    "highlight": [0],
                    "done": [],
                    "vars": {"slow": 0, "fast": 0},
                },
                {
                    "line": 5,
                    "desc": "fast=1 值为 1≠0，与 slow=0 交换，数组变为 [1, 0, 0, 3, 12]，slow=1。",
                    "items": ["1", "0", "0", "3", "12"],
                    "pointers": {"slow": 1, "fast": 1},
                    "highlight": [0, 1],
                    "done": [0],
                    "vars": {"slow": 1, "fast": 1},
                },
                {
                    "line": 4,
                    "desc": "fast=2 值为 0，跳过；fast=3 值为 3≠0，与 slow=1 交换。",
                    "items": ["1", "3", "0", "0", "12"],
                    "pointers": {"slow": 2, "fast": 3},
                    "highlight": [1, 3],
                    "done": [0, 1],
                    "vars": {"slow": 2, "fast": 3},
                },
                {
                    "line": 5,
                    "desc": "fast=4 值为 12≠0，与 slow=2 交换，完成原地移动！",
                    "items": ["1", "3", "12", "0", "0"],
                    "pointers": {"slow": 3, "fast": 4},
                    "highlight": [2, 4],
                    "done": [0, 1, 2],
                    "vars": {"slow": 3, "fast": 4},
                },
            ],
        },
    },
    "W01-11 盛最多水的容器": {
        "lc": "LC 11",
        "title": "盛最多水的容器",
        "difficulty": "中等",
        "pattern": "相向双指针贪心剪枝",
        "intuition": "面积由「宽度 × 较短边」决定。宽度一定会随着指针收缩变小，如果移动较长边，短板不会变高面积必变小；只有移动较短边才有可能换来更高的短板。",
        "complexity": {"time": "O(N)", "space": "O(1)"},
        "code": (
            "def max_area(height: list[int]) -> int:\n"
            "    left, right = 0, len(height) - 1\n"
            "    best = 0\n"
            "    while left < right:\n"
            "        h = min(height[left], height[right])\n"
            "        best = max(best, h * (right - left))\n"
            "        if height[left] < height[right]:\n"
            "            left += 1\n"
            "        else:\n"
            "            right -= 1\n"
            "    return best"
        ),
        "lineNotes": [
            {"line": 2, "text": "左右指针从最宽两端向中间夹逼"},
            {"line": 5, "text": "木桶效应：高度受限于左右两板中较短的那一根"},
            {"line": 7, "text": "谁短移谁——排除掉短板与其余所有板组成的更劣解"},
            {"line": 11, "text": "两指针相遇后返回历史最大面积"},
        ],
        "pitfalls": [
            "面试常追问「两边一样高时移哪边都行吗？」——可以，因为宽度缩小后，只有两边同时比当前更高才能超过当前面积，所以移任一边都不会丢最优解。",
            "宽度是 right - left，不是 right - left + 1（木板没有厚度）。",
        ],
        "anim": {
            "kind": "array_ptr",
            "title": "height = [1, 8, 6, 2, 5, 4, 8, 3, 7]",
            "steps": [
                {
                    "line": 6,
                    "desc": "L=0(1), R=8(7)：面积 = min(1,7) × 8 = 8。左板更短，L 右移。",
                    "items": ["1", "8", "6", "2", "5", "4", "8", "3", "7"],
                    "pointers": {"L": 0, "R": 8},
                    "highlight": [0, 8],
                    "done": [],
                    "vars": {"area": 8, "best": 8},
                },
                {
                    "line": 6,
                    "desc": "L=1(8), R=8(7)：面积 = min(8,7) × 7 = 49，刷新 best！右板更短，R 左移。",
                    "items": ["1", "8", "6", "2", "5", "4", "8", "3", "7"],
                    "pointers": {"L": 1, "R": 8},
                    "highlight": [1, 8],
                    "done": [1, 8],
                    "vars": {"area": 49, "best": 49},
                },
                {
                    "line": 6,
                    "desc": "L=1(8), R=7(3)：面积 = 3 × 6 = 18 < 49；R 继续左移到 6(8)。",
                    "items": ["1", "8", "6", "2", "5", "4", "8", "3", "7"],
                    "pointers": {"L": 1, "R": 7},
                    "highlight": [1, 7],
                    "done": [],
                    "vars": {"area": 18, "best": 49},
                },
                {
                    "line": 6,
                    "desc": "L=1(8), R=6(8)：面积 = 8 × 5 = 40 < 49；后续宽度更小，最终答案 49。",
                    "items": ["1", "8", "6", "2", "5", "4", "8", "3", "7"],
                    "pointers": {"L": 1, "R": 6},
                    "highlight": [1, 6],
                    "done": [1, 8],
                    "vars": {"area": 40, "best": 49},
                },
            ],
        },
    },
    "W01-15 三数之和": {
        "lc": "LC 15",
        "title": "三数之和",
        "difficulty": "中等",
        "pattern": "排序 + 固定一数 + 双指针去重",
        "intuition": "先排序，枚举第一个数 nums[i]，问题瞬间降维成在有序后缀里找两数之和等于 -nums[i]。利用排序特性把重复值都挨在一起，可以在 O(1) 空间内彻底去重。",
        "complexity": {"time": "O(N²)", "space": "O(1)"},
        "code": (
            "def three_sum(nums: list[int]) -> list[list[int]]:\n"
            "    nums.sort()\n"
            "    res: list[list[int]] = []\n"
            "    n = len(nums)\n"
            "    for i in range(n - 2):\n"
            "        if nums[i] > 0:\n"
            "            break\n"
            "        if i > 0 and nums[i] == nums[i - 1]:\n"
            "            continue\n"
            "        l, r = i + 1, n - 1\n"
            "        while l < r:\n"
            "            s = nums[i] + nums[l] + nums[r]\n"
            "            if s == 0:\n"
            "                res.append([nums[i], nums[l], nums[r]])\n"
            "                l += 1\n"
            "                r -= 1\n"
            "                while l < r and nums[l] == nums[l - 1]:\n"
            "                    l += 1\n"
            "                while l < r and nums[r] == nums[r + 1]:\n"
            "                    r -= 1\n"
            "            elif s < 0:\n"
            "                l += 1\n"
            "            else:\n"
            "                r -= 1\n"
            "    return res"
        ),
        "lineNotes": [
            {"line": 6, "text": "最小数已大于 0，后面全是正数不可能凑出 0，直接剪枝"},
            {"line": 8, "text": "外层去重：跳过与前一个相同的 nums[i]（不能写成 nums[i]==nums[i+1]）"},
            {"line": 14, "text": "命中三元组后同时收缩 l、r，再跳过重复值"},
            {"line": 17, "text": "内层去重必须带 l < r 边界保护，防越界"},
        ],
        "pitfalls": [
            "外层去重写成 nums[i] == nums[i+1] 会误删 [-1, -1, 2] 这种合法解；必须和 i-1 比较。",
            "找到一组解后忘记移动 l 和 r 会直接死循环；跳过重复元素时也要检查 l < r。",
        ],
        "anim": {
            "kind": "array_ptr",
            "title": "排序后 nums = [-4, -1, -1, 0, 1, 2]",
            "steps": [
                {
                    "line": 10,
                    "desc": "i=0(-4), l=1(-1), r=5(2)：和=-3 < 0，l 右移到底也凑不出 0。",
                    "items": ["-4", "-1", "-1", "0", "1", "2"],
                    "pointers": {"i": 0, "l": 1, "r": 5},
                    "highlight": [0, 1, 5],
                    "done": [],
                    "auxTitle": "结果 res",
                    "auxItems": [],
                    "vars": {"s": -3},
                },
                {
                    "line": 14,
                    "desc": "i=1(-1), l=2(-1), r=5(2)：和=0！记录 [-1, -1, 2]，l->3, r->4。",
                    "items": ["-4", "-1", "-1", "0", "1", "2"],
                    "pointers": {"i": 1, "l": 2, "r": 5},
                    "highlight": [1, 2, 5],
                    "done": [1, 2, 5],
                    "auxTitle": "结果 res",
                    "auxItems": ["[-1, -1, 2]"],
                    "vars": {"s": 0},
                },
                {
                    "line": 14,
                    "desc": "i=1(-1), l=3(0), r=4(1)：和=0！记录 [-1, 0, 1]，l 与 r 交错结束内层。",
                    "items": ["-4", "-1", "-1", "0", "1", "2"],
                    "pointers": {"i": 1, "l": 3, "r": 4},
                    "highlight": [1, 3, 4],
                    "done": [1, 3, 4],
                    "auxTitle": "结果 res",
                    "auxItems": ["[-1, -1, 2]", "[-1, 0, 1]"],
                    "vars": {"s": 0},
                },
                {
                    "line": 8,
                    "desc": "i=2(-1) 与 nums[1] 重复直接跳过；i=3(0) 无解，返回两组结果。",
                    "items": ["-4", "-1", "-1", "0", "1", "2"],
                    "pointers": {"i": 2},
                    "highlight": [2],
                    "done": [],
                    "auxTitle": "结果 res",
                    "auxItems": ["[-1, -1, 2]", "[-1, 0, 1]"],
                    "vars": {"skip": "nums[2]==nums[1]"},
                },
            ],
        },
    },
    "W01-560 和为 K 的子数组": {
        "lc": "LC 560",
        "title": "和为 K 的子数组",
        "difficulty": "中等",
        "pattern": "前缀和 + 哈希计数",
        "intuition": "子数组 [l..r] 的和等于 pre[r] - pre[l-1]。遍历到当前前缀和 pre 时，只要知道历史上出现过多少次 pre - k，就能立刻累加所有以当前位置结尾的合法子数组个数。",
        "complexity": {"time": "O(N)", "space": "O(N)"},
        "code": (
            "from collections import defaultdict\n"
            "\n"
            "def subarray_sum(nums: list[int], k: int) -> int:\n"
            "    cnt: dict[int, int] = defaultdict(int)\n"
            "    cnt[0] = 1\n"
            "    pre = ans = 0\n"
            "    for x in nums:\n"
            "        pre += x\n"
            "        ans += cnt[pre - k]\n"
            "        cnt[pre] += 1\n"
            "    return ans"
        ),
        "lineNotes": [
            {"line": 5, "text": "核心初始化 cnt[0]=1：代表空前缀，处理从下标 0 开始和恰为 k 的子数组"},
            {"line": 8, "text": "累加得到当前位置的前缀和 pre"},
            {"line": 9, "text": "先查 pre - k 的历史出现次数并计入答案"},
            {"line": 10, "text": "再把当前 pre 写入哈希表，防止 k=0 时把自身算成空子数组"},
        ],
        "pitfalls": [
            "数组可能包含负数和 0，前缀和不再单调，所以绝对不能用滑动窗口！",
            "忘记初始化 cnt[0] = 1 会漏掉所有从下标 0 开始的合法子数组；先写 cnt[pre]+=1 再查 cnt[pre-k] 会在 k=0 时多算空数组。",
        ],
        "anim": {
            "kind": "array_ptr",
            "title": "nums = [1, 2, 1, -1, 2], k = 3",
            "steps": [
                {
                    "line": 5,
                    "desc": "初始化前缀和计数 cnt = {0: 1}，pre=0, ans=0。",
                    "items": ["1", "2", "1", "-1", "2"],
                    "pointers": {"i": 0},
                    "highlight": [0],
                    "done": [],
                    "auxTitle": "前缀和频次 cnt",
                    "auxItems": ["0:1"],
                    "vars": {"pre": 0, "ans": 0},
                },
                {
                    "line": 9,
                    "desc": "i=0(1): pre=1, 查 pre-k=-2 (0次)；记录 1:1。",
                    "items": ["1", "2", "1", "-1", "2"],
                    "pointers": {"i": 0},
                    "highlight": [0],
                    "done": [],
                    "auxTitle": "前缀和频次 cnt",
                    "auxItems": ["0:1", "1:1"],
                    "vars": {"pre": 1, "need": -2, "ans": 0},
                },
                {
                    "line": 9,
                    "desc": "i=1(2): pre=3, 查 pre-k=0 命中 1 次([1,2])，ans=1；记录 3:1。",
                    "items": ["1", "2", "1", "-1", "2"],
                    "pointers": {"i": 1},
                    "highlight": [0, 1],
                    "done": [0, 1],
                    "auxTitle": "前缀和频次 cnt",
                    "auxItems": ["0:1", "1:1", "3:1"],
                    "vars": {"pre": 3, "need": 0, "ans": 1},
                },
                {
                    "line": 9,
                    "desc": "i=2(1)得pre=4(查1命中[2,1],ans=2)；i=3(-1)得pre=3(查0命中,ans=3)。",
                    "items": ["1", "2", "1", "-1", "2"],
                    "pointers": {"i": 3},
                    "highlight": [0, 1, 2, 3],
                    "done": [1, 2],
                    "auxTitle": "前缀和频次 cnt",
                    "auxItems": ["0:1", "1:1", "3:2", "4:1"],
                    "vars": {"pre": 3, "need": 0, "ans": 3},
                },
                {
                    "line": 11,
                    "desc": "i=4(2): pre=5, 查 pre-k=2(0次)，最终返回 ans = 3。",
                    "items": ["1", "2", "1", "-1", "2"],
                    "pointers": {"i": 4},
                    "highlight": [4],
                    "done": [0, 1, 2, 3],
                    "auxTitle": "前缀和频次 cnt",
                    "auxItems": ["0:1", "1:1", "3:2", "4:1", "5:1"],
                    "vars": {"pre": 5, "ans": 3},
                },
            ],
        },
    },
    "W01-189 轮转数组": {
        "lc": "LC 189",
        "title": "轮转数组",
        "difficulty": "中等",
        "pattern": "三次原地翻转",
        "intuition": "把数组右移 k 步等价于把末尾 k 个元素整块搬到最前面。先整体翻转，再分别翻转前 k 个和后 n-k 个，就能在 O(1) 额外空间内完美复原两段内部顺序。",
        "complexity": {"time": "O(N)", "space": "O(1)"},
        "code": (
            "def rotate(nums: list[int], k: int) -> None:\n"
            "    n = len(nums)\n"
            "    k %= n\n"
            "    def rev(l: int, r: int) -> None:\n"
            "        while l < r:\n"
            "            nums[l], nums[r] = nums[r], nums[l]\n"
            "            l += 1\n"
            "            r -= 1\n"
            "    rev(0, n - 1)\n"
            "    rev(0, k - 1)\n"
            "    rev(k, n - 1)"
        ),
        "lineNotes": [
            {"line": 3, "text": "k 可能大于数组长度 n，必须先取模 k %= n"},
            {"line": 9, "text": "第 1 步：整体翻转，把后 k 个元素翻到前面（顺序暂逆）"},
            {"line": 10, "text": "第 2 步：翻转前 k 个，恢复它们的相对顺序"},
            {"line": 11, "text": "第 3 步：翻转剩余 n-k 个，恢复原前半段的相对顺序"},
        ],
        "pitfalls": [
            "忘记 k %= n 时，若 k > len(nums) 会触发 IndexError 越界。",
            "在 Python 中写 nums = nums[-k:] + nums[:-k] 只是重新绑定局部变量，不会原地修改调用方传入的列表（切片赋值需写 nums[:] = ...，且占用 O(N) 空间）。",
        ],
        "anim": {
            "kind": "array_ptr",
            "title": "nums = [1, 2, 3, 4, 5, 6, 7], k = 3",
            "steps": [
                {
                    "line": 3,
                    "desc": "n=7, k = 3 % 7 = 3，准备执行三次原地翻转。",
                    "items": ["1", "2", "3", "4", "5", "6", "7"],
                    "pointers": {"L": 0, "R": 6},
                    "highlight": [4, 5, 6],
                    "done": [],
                    "vars": {"n": 7, "k": 3},
                },
                {
                    "line": 9,
                    "desc": "第 1 次 rev(0, 6)：整体翻转 -> [7, 6, 5, 4, 3, 2, 1]。",
                    "items": ["7", "6", "5", "4", "3", "2", "1"],
                    "pointers": {"L": 0, "R": 6},
                    "highlight": [0, 1, 2, 3, 4, 5, 6],
                    "done": [],
                    "vars": {"step": "rev(0,6)"},
                },
                {
                    "line": 10,
                    "desc": "第 2 次 rev(0, 2)：翻转前 3 个 -> [5, 6, 7, 4, 3, 2, 1]。",
                    "items": ["5", "6", "7", "4", "3", "2", "1"],
                    "pointers": {"L": 0, "R": 2},
                    "highlight": [0, 1, 2],
                    "done": [0, 1, 2],
                    "vars": {"step": "rev(0,2)"},
                },
                {
                    "line": 11,
                    "desc": "第 3 次 rev(3, 6)：翻转后 4 个 -> [5, 6, 7, 1, 2, 3, 4]，完成！",
                    "items": ["5", "6", "7", "1", "2", "3", "4"],
                    "pointers": {"L": 3, "R": 6},
                    "highlight": [3, 4, 5, 6],
                    "done": [0, 1, 2, 3, 4, 5, 6],
                    "vars": {"step": "rev(3,6)"},
                },
            ],
        },
    },
    "W01-238 除自身以外数组的乘积": {
        "lc": "LC 238",
        "title": "除自身以外数组的乘积",
        "difficulty": "中等",
        "pattern": "前缀积 × 后缀积（O(1) 额外空间）",
        "intuition": "题目禁止用除法（且数组可能有 0）。第 i 位的答案正好是「左边所有数的乘积 × 右边所有数的乘积」：第一趟把前缀积直接写进输出数组 ans，第二趟用单变量 suffix 从右往左累乘即可。",
        "complexity": {"time": "O(N)", "space": "O(1)"},
        "code": (
            "def product_except_self(nums: list[int]) -> list[int]:\n"
            "    n = len(nums)\n"
            "    ans = [1] * n\n"
            "    prefix = 1\n"
            "    for i in range(n):\n"
            "        ans[i] = prefix\n"
            "        prefix *= nums[i]\n"
            "    suffix = 1\n"
            "    for i in range(n - 1, -1, -1):\n"
            "        ans[i] *= suffix\n"
            "        suffix *= nums[i]\n"
            "    return ans"
        ),
        "lineNotes": [
            {"line": 3, "text": "输出数组 ans 本身不计入额外空间，复用它存前缀积"},
            {"line": 6, "text": "先填 ans[i] 再乘 nums[i]，确保不含 nums[i] 自身"},
            {"line": 10, "text": "从右向左用滚动变量 suffix 乘上右侧乘积"},
            {"line": 11, "text": "更新 suffix 供左边下一个位置使用"},
        ],
        "pitfalls": [
            "先更新 prefix *= nums[i] 再写 ans[i] 会把自身也乘进去。",
            "不能用「总乘积除以 nums[i]」，数组中只要出现一个或多个 0 就会除零崩溃。",
        ],
        "anim": {
            "kind": "array_ptr",
            "title": "nums = [1, 2, 3, 4]",
            "steps": [
                {
                    "line": 6,
                    "desc": "左扫前缀积：i=0,1 填入 ans[0]=1, ans[1]=1。",
                    "items": ["1", "2", "3", "4"],
                    "pointers": {"i": 1},
                    "highlight": [0, 1],
                    "done": [],
                    "auxTitle": "输出数组 ans",
                    "auxItems": ["1", "1", "1", "1"],
                    "vars": {"prefix": 2},
                },
                {
                    "line": 7,
                    "desc": "左扫结束：ans 存满每个位置左侧乘积 [1, 1, 2, 6]。",
                    "items": ["1", "2", "3", "4"],
                    "pointers": {"i": 3},
                    "highlight": [2, 3],
                    "done": [],
                    "auxTitle": "输出数组 ans",
                    "auxItems": ["1", "1", "2", "6"],
                    "vars": {"prefix": 24},
                },
                {
                    "line": 10,
                    "desc": "右扫后缀积：i=3 乘 1 得 6(suffix->4)；i=2 乘 4 得 8(suffix->12)。",
                    "items": ["1", "2", "3", "4"],
                    "pointers": {"i": 2},
                    "highlight": [2, 3],
                    "done": [2, 3],
                    "auxTitle": "输出数组 ans",
                    "auxItems": ["1", "1", "8", "6"],
                    "vars": {"suffix": 12},
                },
                {
                    "line": 12,
                    "desc": "i=1 乘 12 得 12(suffix->24)；i=0 乘 24 得 24，返回 [24, 12, 8, 6]。",
                    "items": ["1", "2", "3", "4"],
                    "pointers": {"i": 0},
                    "highlight": [0, 1],
                    "done": [0, 1, 2, 3],
                    "auxTitle": "输出数组 ans",
                    "auxItems": ["24", "12", "8", "6"],
                    "vars": {"suffix": 24},
                },
            ],
        },
    },
    # =========================================================================
    # W02: 滑动窗口 / 链表 / LRU (9 problems)
    # =========================================================================
    "W02-3 无重复字符的最长子串": {
        "lc": "LC 3",
        "title": "无重复字符的最长子串",
        "difficulty": "中等",
        "pattern": "滑动窗口 + 最近位置跳转",
        "intuition": "右指针 r 不断吞进新字符；如果字符 ch 在当前窗口内出现过，左指针 l 直接跳到它上次出现位置的下一格（且不能回退），始终保持窗口内无重复。",
        "complexity": {"time": "O(N)", "space": "O(|Σ|)"},
        "code": (
            "def length_of_longest_substring(s: str) -> int:\n"
            "    last: dict[str, int] = {}\n"
            "    left = best = 0\n"
            "    for right, ch in enumerate(s):\n"
            "        if ch in last and last[ch] >= left:\n"
            "            left = last[ch] + 1\n"
            "        last[ch] = right\n"
            "        best = max(best, right - left + 1)\n"
            "    return best"
        ),
        "lineNotes": [
            {"line": 2, "text": "last 记录每个字符最近一次出现的下标"},
            {"line": 5, "text": "必须判断 last[ch] >= left，忽略掉已在窗口左侧的历史旧位置"},
            {"line": 6, "text": "窗口左边界一步跳到重复字符的下一位"},
            {"line": 8, "text": "每次更新窗口最大长度 right - left + 1"},
        ],
        "pitfalls": [
            '漏写 last[ch] >= left（或 max(left, last[ch]+1)）会导致 left 倒退，典型反例是 "abba"。',
            "空字符串输入时循环不执行，best 应返回 0。",
        ],
        "anim": {
            "kind": "array_ptr",
            "title": 's = "abcabcbb"',
            "steps": [
                {
                    "line": 8,
                    "desc": 'r=0..2 依次加入 "a","b","c"，窗口无重复，best 升至 3。',
                    "items": ["a", "b", "c", "a", "b", "c", "b", "b"],
                    "pointers": {"L": 0, "R": 2},
                    "highlight": [2],
                    "done": [0, 1, 2],
                    "window": [0, 2],
                    "auxTitle": "最近位置 last",
                    "auxItems": ["a:0", "b:1", "c:2"],
                    "vars": {"L": 0, "R": 2, "best": 3},
                },
                {
                    "line": 6,
                    "desc": 'r=3 遇到 "a"，last["a"]=0 >= L(0)，L 直接跳到 0+1=1！',
                    "items": ["a", "b", "c", "a", "b", "c", "b", "b"],
                    "pointers": {"L": 1, "R": 3},
                    "highlight": [0, 3],
                    "done": [],
                    "window": [1, 3],
                    "auxTitle": "最近位置 last",
                    "auxItems": ["a:3", "b:1", "c:2"],
                    "vars": {"L": 1, "R": 3, "best": 3},
                },
                {
                    "line": 6,
                    "desc": 'r=4 遇 "b" 使 L->2；r=5 遇 "c" 使 L->3，窗口 [3..5] 长度仍为 3。',
                    "items": ["a", "b", "c", "a", "b", "c", "b", "b"],
                    "pointers": {"L": 3, "R": 5},
                    "highlight": [5],
                    "done": [],
                    "window": [3, 5],
                    "auxTitle": "最近位置 last",
                    "auxItems": ["a:3", "b:4", "c:5"],
                    "vars": {"L": 3, "R": 5, "best": 3},
                },
                {
                    "line": 9,
                    "desc": 'r=6,7 连续遇到 "b"，L 缩至 5 再到 7，全程最大长度 best = 3。',
                    "items": ["a", "b", "c", "a", "b", "c", "b", "b"],
                    "pointers": {"L": 7, "R": 7},
                    "highlight": [7],
                    "done": [0, 1, 2],
                    "window": [7, 7],
                    "auxTitle": "最近位置 last",
                    "auxItems": ["a:3", "b:7", "c:5"],
                    "vars": {"L": 7, "R": 7, "best": 3},
                },
            ],
        },
    },
    "W02-438 字母异位词": {
        "lc": "LC 438",
        "title": "找到字符串中所有字母异位词",
        "difficulty": "中等",
        "pattern": "定长滑动窗口 + 频次数组",
        "intuition": "异位词长度固定为 len(p)。维护一个大小为 len(p) 的定长窗口，每次右移一格只需 +1 进窗字符、-1 出窗字符，再 O(26) 比较窗口频次与目标频次是否一致。",
        "complexity": {"time": "O(N)", "space": "O(1)"},
        "code": (
            "def find_anagrams(s: str, p: str) -> list[int]:\n"
            "    m, n = len(p), len(s)\n"
            "    if n < m:\n"
            "        return []\n"
            "    need, win = [0] * 26, [0] * 26\n"
            "    for ch in p:\n"
            "        need[ord(ch) - 97] += 1\n"
            "    res: list[int] = []\n"
            "    for r, ch in enumerate(s):\n"
            "        win[ord(ch) - 97] += 1\n"
            "        if r >= m:\n"
            "            win[ord(s[r - m]) - 97] -= 1\n"
            "        if win == need:\n"
            "            res.append(r - m + 1)\n"
            "    return res"
        ),
        "lineNotes": [
            {"line": 3, "text": "s 比 p 短时不可能存在异位词，提前返回空列表"},
            {"line": 5, "text": "两个定长 26 数组分别统计目标 p 与当前窗口频次"},
            {"line": 11, "text": "窗口超长时把最左侧 s[r - m] 移出，保持窗口宽度恒为 m"},
            {"line": 13, "text": "26 维数组 O(1) 对比相等，即命中起始下标 r - m + 1"},
        ],
        "pitfalls": [
            "忘记处理 len(s) < len(p) 边界条件，或在 r < m-1 时就误判起始下标为负数。",
            "用 Counter 直接比对虽然能过，但删除归零键很关键；定长 26 维数组最干净且无哈希开销。",
        ],
        "anim": {
            "kind": "array_ptr",
            "title": 's = "cbaebabacd", p = "abc"',
            "steps": [
                {
                    "line": 14,
                    "desc": 'r=2，窗口 [0..2]="cba"，频次 {a:1,b:1,c:1} 等于 need，收集下标 0！',
                    "items": ["c", "b", "a", "e", "b", "a", "b", "a", "c", "d"],
                    "pointers": {"L": 0, "R": 2},
                    "highlight": [0, 1, 2],
                    "done": [0],
                    "window": [0, 2],
                    "auxTitle": "命中起点 res",
                    "auxItems": ["0"],
                    "vars": {"win": "a1b1c1", "match": True},
                },
                {
                    "line": 12,
                    "desc": 'r=3 进 "e" 出 "c"，窗口 [1..3]="bae"，与 need 不匹配。',
                    "items": ["c", "b", "a", "e", "b", "a", "b", "a", "c", "d"],
                    "pointers": {"L": 1, "R": 3},
                    "highlight": [3],
                    "done": [0],
                    "window": [1, 3],
                    "auxTitle": "命中起点 res",
                    "auxItems": ["0"],
                    "vars": {"win": "a1b1e1", "match": False},
                },
                {
                    "line": 14,
                    "desc": '窗口滑到 [6..8]="bac"，频次再次等于 {a:1,b:1,c:1}，收集下标 6！',
                    "items": ["c", "b", "a", "e", "b", "a", "b", "a", "c", "d"],
                    "pointers": {"L": 6, "R": 8},
                    "highlight": [6, 7, 8],
                    "done": [0, 6],
                    "window": [6, 8],
                    "auxTitle": "命中起点 res",
                    "auxItems": ["0", "6"],
                    "vars": {"win": "a1b1c1", "match": True},
                },
                {
                    "line": 15,
                    "desc": 'r=9 进 "d" 出 "b"，窗口 "acd" 不匹配，结束返回 [0, 6]。',
                    "items": ["c", "b", "a", "e", "b", "a", "b", "a", "c", "d"],
                    "pointers": {"L": 7, "R": 9},
                    "highlight": [9],
                    "done": [0, 6],
                    "window": [7, 9],
                    "auxTitle": "命中起点 res",
                    "auxItems": ["0", "6"],
                    "vars": {"ans": "[0, 6]"},
                },
            ],
        },
    },
    "W02-160 相交链表": {
        "lc": "LC 160",
        "title": "相交链表",
        "difficulty": "简单",
        "pattern": "双指针走完换道抵消长度差",
        "intuition": "两条链表长度不同导致指针无法同步到达交点；让 pA 走完 A 去走 B，pB 走完 B 去走 A，两人走过的总路程都是 a+c+b，必然在第一个交点（或同时到 None）相遇。",
        "complexity": {"time": "O(M+N)", "space": "O(1)"},
        "code": (
            "def get_intersection_node(headA: ListNode | None, headB: ListNode | None) -> ListNode | None:\n"
            "    pA, pB = headA, headB\n"
            "    while pA is not pB:\n"
            "        pA = pA.next if pA else headB\n"
            "        pB = pB.next if pB else headA\n"
            "    return pA"
        ),
        "lineNotes": [
            {"line": 3, "text": "用对象身份 is not 比较节点引用，而非比较节点 val"},
            {"line": 4, "text": "pA 走到 None 才切到 headB（多走一步 None 保证不相交时也能同时停在 None）"},
            {"line": 5, "text": "pB 同理切到 headA，抵消两链表的长度差"},
            {"line": 6, "text": "相交返回交点，不相交返回 None"},
        ],
        "pitfalls": [
            "写成 if pA.next is None: pA = headB 会跳过 None，若两链表不相交将陷入死循环。",
            "相交指的是同一个内存节点对象（is），不是节点值相等（==）。",
        ],
        "anim": {
            "kind": "linked_list",
            "title": "A: 4->1->[8->5], B: 5->6->1->[8->5]",
            "steps": [
                {
                    "line": 2,
                    "desc": "pA 从 A 头(4)出发，pB 从 B 头(5)出发（B 比 A 长 1 步）。",
                    "items": ["A:4", "A:1", "8*", "5*", "B:5", "B:6", "B:1"],
                    "pointers": {"pA": 0, "pB": 4},
                    "highlight": [0, 4],
                    "done": [],
                    "vars": {"step": 0},
                },
                {
                    "line": 4,
                    "desc": "走 4 步后 pA 率先抵达 A 尾 None，准备换道到 headB；pB 正在节点 8*。",
                    "items": ["A:4", "A:1", "8*", "5*", "B:5", "B:6", "B:1"],
                    "pointers": {"pA": 4, "pB": 3},
                    "highlight": [4, 3],
                    "done": [],
                    "auxTitle": "换道记录",
                    "auxItems": ["pA -> headB(B:5)"],
                    "vars": {"step": 4},
                },
                {
                    "line": 5,
                    "desc": "再走 1 步 pB 抵达 None 并换道到 headA(A:4)，此时两指针距离 8* 均为 2 步！",
                    "items": ["A:4", "A:1", "8*", "5*", "B:5", "B:6", "B:1"],
                    "pointers": {"pA": 5, "pB": 0},
                    "highlight": [5, 0],
                    "done": [],
                    "auxTitle": "换道记录",
                    "auxItems": ["pA -> headB", "pB -> headA"],
                    "vars": {"step": 5},
                },
                {
                    "line": 6,
                    "desc": "再同步前进 2 步，pA 与 pB 在交点 8* 精准相遇，返回节点 8*！",
                    "items": ["A:4", "A:1", "8*", "5*", "B:5", "B:6", "B:1"],
                    "pointers": {"pA": 2, "pB": 2},
                    "highlight": [2],
                    "done": [2, 3],
                    "auxTitle": "相遇节点",
                    "auxItems": ["8*"],
                    "vars": {"ans": "Node(8)"},
                },
            ],
        },
    },
    "W02-206 反转链表": {
        "lc": "LC 206",
        "title": "反转链表",
        "difficulty": "简单",
        "pattern": "三指针原地迭代反转",
        "intuition": "改写 cur.next = prev 会立刻断掉去往后续节点的路，所以只要在翻转箭头前先用 nxt 暂存 cur.next，再把 prev 和 cur 同步右移一格即可。",
        "complexity": {"time": "O(N)", "space": "O(1)"},
        "code": (
            "def reverse_list(head: ListNode | None) -> ListNode | None:\n"
            "    prev: ListNode | None = None\n"
            "    cur = head\n"
            "    while cur:\n"
            "        nxt = cur.next\n"
            "        cur.next = prev\n"
            "        prev = cur\n"
            "        cur = nxt\n"
            "    return prev"
        ),
        "lineNotes": [
            {"line": 2, "text": "prev 初始为 None，原头节点翻转后将成为新尾节点指向 None"},
            {"line": 5, "text": "先备份 nxt = cur.next，防止断链丢失后半段"},
            {"line": 6, "text": "核心操作：把当前节点的指针反向指向 prev"},
            {"line": 9, "text": "循环结束时 cur 为 None，prev 才是反转后的新表头"},
        ],
        "pitfalls": [
            "返回 cur 而不是 prev（循环结束 cur 已经是 None）。",
            "递归写法若忘记把 head.next = None 会导致头两个节点形成死环。",
        ],
        "anim": {
            "kind": "linked_list",
            "title": "head = 1 -> 2 -> 3 -> 4",
            "steps": [
                {
                    "line": 3,
                    "desc": "初始 prev=None, cur=1。",
                    "items": ["1", "2", "3", "4"],
                    "pointers": {"cur": 0},
                    "highlight": [0],
                    "done": [],
                    "auxTitle": "已反转部分",
                    "auxItems": ["None"],
                    "vars": {"prev": "None", "cur": 1},
                },
                {
                    "line": 6,
                    "desc": "备份 nxt=2，令 1->None；prev 移到 1，cur 移到 2。",
                    "items": ["1", "2", "3", "4"],
                    "pointers": {"prev": 0, "cur": 1},
                    "highlight": [0, 1],
                    "done": [0],
                    "auxTitle": "已反转部分",
                    "auxItems": ["1 -> None"],
                    "vars": {"prev": 1, "cur": 2},
                },
                {
                    "line": 6,
                    "desc": "令 2->1，再令 3->2；prev 到 3，cur 到 4。",
                    "items": ["1", "2", "3", "4"],
                    "pointers": {"prev": 2, "cur": 3},
                    "highlight": [2, 3],
                    "done": [0, 1, 2],
                    "auxTitle": "已反转部分",
                    "auxItems": ["3 -> 2 -> 1"],
                    "vars": {"prev": 3, "cur": 4},
                },
                {
                    "line": 9,
                    "desc": "令 4->3，cur 变为 None 退出循环，返回新头 prev=4！",
                    "items": ["1", "2", "3", "4"],
                    "pointers": {"prev": 3},
                    "highlight": [3],
                    "done": [0, 1, 2, 3],
                    "auxTitle": "最终链表",
                    "auxItems": ["4 -> 3 -> 2 -> 1"],
                    "vars": {"return": 4},
                },
            ],
        },
    },
    "W02-234 回文链表": {
        "lc": "LC 234",
        "title": "回文链表",
        "difficulty": "简单",
        "pattern": "快慢指针找中点 + 反转后半段",
        "intuition": "链表不能从尾部往前读。用快慢指针一次找到中点，原地把后半段链表反转，再从头和中点同时向后逐个比对，就能达到 O(1) 空间复杂度。",
        "complexity": {"time": "O(N)", "space": "O(1)"},
        "code": (
            "def is_palindrome(head: ListNode | None) -> bool:\n"
            "    slow = fast = head\n"
            "    while fast and fast.next:\n"
            "        slow = slow.next\n"
            "        fast = fast.next.next\n"
            "    prev: ListNode | None = None\n"
            "    while slow:\n"
            "        nxt = slow.next\n"
            "        slow.next = prev\n"
            "        prev = slow\n"
            "        slow = nxt\n"
            "    p1, p2 = head, prev\n"
            "    while p2:\n"
            "        if p1.val != p2.val:\n"
            "            return False\n"
            "        p1, p2 = p1.next, p2.next\n"
            "    return True"
        ),
        "lineNotes": [
            {"line": 3, "text": "快指针每次走两步，结束时 slow 停在后半段起点（奇数长度停在正中）"},
            {"line": 7, "text": "复用反转链表模板，原地反转 [slow..末尾]"},
            {"line": 13, "text": "以较短（或等长）的后半段 p2 为终止条件逐项对比"},
            {"line": 17, "text": "全部匹配说明是回文链表"},
        ],
        "pitfalls": [
            "奇数长度如 1->2->1 时，前半段多一个中点节点，所以比对循环条件必须用 while p2（而不是 while p1）。",
            "面试官可能追问「不能破坏原链表结构怎么办」——比对完成后把后半段再反转一次接回即可。",
        ],
        "anim": {
            "kind": "linked_list",
            "title": "head = 1 -> 2 -> 2 -> 1",
            "steps": [
                {
                    "line": 3,
                    "desc": "初始 slow=0, fast=0，准备快慢指针寻找中点。",
                    "items": ["1", "2", "2", "1"],
                    "pointers": {"slow": 0, "fast": 0},
                    "highlight": [0],
                    "done": [],
                    "vars": {"phase": "找中点"},
                },
                {
                    "line": 5,
                    "desc": "fast 走出末尾，slow 精准停在后半段起点下标 2(值 2)。",
                    "items": ["1", "2", "2", "1"],
                    "pointers": {"slow": 2},
                    "highlight": [2, 3],
                    "done": [],
                    "vars": {"mid": "idx 2"},
                },
                {
                    "line": 10,
                    "desc": "原地反转后半段：原 2->1 变为 1->2，prev 指向尾节点 1。",
                    "items": ["1", "2", "1", "2"],
                    "pointers": {"p1": 0, "p2": 2},
                    "highlight": [2, 3],
                    "done": [],
                    "auxTitle": "后半段已反转",
                    "auxItems": ["p1: 1->2", "p2: 1->2"],
                    "vars": {"phase": "反转完成"},
                },
                {
                    "line": 14,
                    "desc": "p1=1 与 p2=1 相等，推进后 p1=2 与 p2=2 也相等，返回 True！",
                    "items": ["1", "2", "1", "2"],
                    "pointers": {"p1": 1, "p2": 3},
                    "highlight": [1, 3],
                    "done": [0, 1, 2, 3],
                    "auxTitle": "比对结果",
                    "auxItems": ["1==1", "2==2", "True"],
                    "vars": {"ans": True},
                },
            ],
        },
    },
    "W02-21 合并有序链表": {
        "lc": "LC 21",
        "title": "合并两个有序链表",
        "difficulty": "简单",
        "pattern": "哑节点 + 双指针归并",
        "intuition": "新建一个虚拟头节点 dummy 消除「头节点是谁」的特判；每次比较 list1 和 list2 当前值，把较小的节点接到 tail 后面，最后把剩余非空链表整段挂上。",
        "complexity": {"time": "O(M+N)", "space": "O(1)"},
        "code": (
            "def merge_two_lists(l1: ListNode | None, l2: ListNode | None) -> ListNode | None:\n"
            "    dummy = tail = ListNode(0)\n"
            "    while l1 and l2:\n"
            "        if l1.val <= l2.val:\n"
            "            tail.next, l1 = l1, l1.next\n"
            "        else:\n"
            "            tail.next, l2 = l2, l2.next\n"
            "        tail = tail.next\n"
            "    tail.next = l1 or l2\n"
            "    return dummy.next"
        ),
        "lineNotes": [
            {"line": 2, "text": "dummy 哨兵节点统一处理空链表与头节点插入逻辑"},
            {"line": 4, "text": "取较小节点接到 tail 后面并推进对应链表指针"},
            {"line": 8, "text": "tail 永远指向已合并部分的最后一个节点"},
            {"line": 9, "text": "其中一条耗尽后，直接把另一条剩余部分整段挂接，无需再遍历"},
        ],
        "pitfalls": [
            "返回 dummy 而不是 dummy.next，会把哨兵值 0 混入结果。",
            "循环结束后忘记写 tail.next = l1 or l2，导致剩余节点全部丢失。",
        ],
        "anim": {
            "kind": "linked_list",
            "title": "l1 = 1->2->4, l2 = 1->3->4",
            "steps": [
                {
                    "line": 4,
                    "desc": "l1=1 <= l2=1，挂接 l1 的 1，l1 前进到 2。",
                    "items": ["L1:1", "L1:2", "L1:4", "L2:1", "L2:3", "L2:4"],
                    "pointers": {"l1": 0, "l2": 3},
                    "highlight": [0],
                    "done": [0],
                    "auxTitle": "合并链表",
                    "auxItems": ["1"],
                    "vars": {"pick": "L1:1"},
                },
                {
                    "line": 7,
                    "desc": "l1=2 > l2=1，挂接 l2 的 1，l2 前进到 3。",
                    "items": ["L1:1", "L1:2", "L1:4", "L2:1", "L2:3", "L2:4"],
                    "pointers": {"l1": 1, "l2": 3},
                    "highlight": [3],
                    "done": [0, 3],
                    "auxTitle": "合并链表",
                    "auxItems": ["1", "1"],
                    "vars": {"pick": "L2:1"},
                },
                {
                    "line": 5,
                    "desc": "l1=2 < l2=3 挂 2；随后 l2=3 < l1=4 挂 3。",
                    "items": ["L1:1", "L1:2", "L1:4", "L2:1", "L2:3", "L2:4"],
                    "pointers": {"l1": 2, "l2": 5},
                    "highlight": [1, 4],
                    "done": [0, 1, 3, 4],
                    "auxTitle": "合并链表",
                    "auxItems": ["1", "1", "2", "3"],
                    "vars": {"l1": 4, "l2": 4},
                },
                {
                    "line": 9,
                    "desc": "挂接 L1:4 后 l1 为空，tail.next 直接接上剩余 L2:4，返回 dummy.next！",
                    "items": ["L1:1", "L1:2", "L1:4", "L2:1", "L2:3", "L2:4"],
                    "pointers": {"l2": 5},
                    "highlight": [2, 5],
                    "done": [0, 1, 2, 3, 4, 5],
                    "auxTitle": "合并链表",
                    "auxItems": ["1", "1", "2", "3", "4", "4"],
                    "vars": {"done": True},
                },
            ],
        },
    },
    "W02-141/142 环形链表 I/II": {
        "lc": "LC 141/142",
        "title": "环形链表 I / II（判环与找入环点）",
        "difficulty": "中等",
        "pattern": "Floyd 快慢指针判环 + 数学推导找入口",
        "intuition": "快指针每次走 2 步、慢指针走 1 步，有环必在环内相遇（LC 141）。相遇时设头到入口为 a、入口到相遇点为 b、相遇点回入口为 c，由 2(a+b)=a+b+k(b+c) 得 a=c+(k-1)环长，把一个指针放回头节点同速走必在入口相遇（LC 142）。",
        "complexity": {"time": "O(N)", "space": "O(1)"},
        "code": (
            "def detect_cycle(head: ListNode | None) -> ListNode | None:\n"
            "    slow = fast = head\n"
            "    while fast and fast.next:\n"
            "        slow = slow.next\n"
            "        fast = fast.next.next\n"
            "        if slow is fast:\n"
            "            ptr = head\n"
            "            while ptr is not slow:\n"
            "                ptr = ptr.next\n"
            "                slow = slow.next\n"
            "            return ptr\n"
            "    return None"
        ),
        "lineNotes": [
            {"line": 3, "text": "fast 每次跳两格，必须同时检查 fast 和 fast.next 非空"},
            {"line": 6, "text": "若只需 LC 141 判环，此处直接 return True 即可"},
            {"line": 7, "text": "相遇后派新指针 ptr 从 head 出发，与 slow 保持同速 1 步"},
            {"line": 11, "text": "再次相遇处即为环的唯一入口节点"},
        ],
        "pitfalls": [
            "初始时 slow 和 fast 都在 head，不能在移动前判断 slow is fast，否则必误判有环。",
            "面试常追问「为什么快指针步长是 2 而不是 3」——步长差为 1 保证快指针不会跨过慢指针，步长 2 路程最短。",
        ],
        "anim": {
            "kind": "linked_list",
            "title": "3 -> 2 -> 0 -> -4 (尾节点 -4 指回 2)",
            "steps": [
                {
                    "line": 2,
                    "desc": "slow、fast 同在头节点 3 出发（环入口为节点 2）。",
                    "items": ["3", "2(入口)", "0", "-4(->2)"],
                    "pointers": {"slow": 0, "fast": 0},
                    "highlight": [0],
                    "done": [],
                    "vars": {"step": 0},
                },
                {
                    "line": 5,
                    "desc": "第 1 步：slow->2，fast->0；第 2 步：slow->0，fast->2。",
                    "items": ["3", "2(入口)", "0", "-4(->2)"],
                    "pointers": {"slow": 2, "fast": 1},
                    "highlight": [1, 2],
                    "done": [],
                    "vars": {"step": 2},
                },
                {
                    "line": 6,
                    "desc": "第 3 步：slow->-4，fast 经 0 也到 -4，首次相遇！确认有环。",
                    "items": ["3", "2(入口)", "0", "-4(->2)"],
                    "pointers": {"slow": 3, "fast": 3},
                    "highlight": [3],
                    "done": [],
                    "auxTitle": "判环结果",
                    "auxItems": ["相遇于 -4 -> 有环"],
                    "vars": {"meet": -4},
                },
                {
                    "line": 11,
                    "desc": "ptr 从头节点 3、slow 从 -4 各走 1 步，双双抵达入口节点 2！",
                    "items": ["3", "2(入口)", "0", "-4(->2)"],
                    "pointers": {"ptr": 1, "slow": 1},
                    "highlight": [1],
                    "done": [1],
                    "auxTitle": "入环点",
                    "auxItems": ["Node(2)"],
                    "vars": {"entry": 2},
                },
            ],
        },
    },
    "W02-19 删除倒数第 N 个节点": {
        "lc": "LC 19",
        "title": "删除链表的倒数第 N 个结点",
        "difficulty": "中等",
        "pattern": "哑节点 + 间距 N 的快慢指针",
        "intuition": "要删掉倒数第 N 个节点，核心是停在它的前驱（倒数第 N+1 个）。让 fast 先走 N 步拉开固定间距，再一起走到末尾，slow 就正好停在待删节点的前一位。",
        "complexity": {"time": "O(N)", "space": "O(1)"},
        "code": (
            "def remove_nth_from_end(head: ListNode | None, n: int) -> ListNode | None:\n"
            "    dummy = ListNode(0, head)\n"
            "    fast = slow = dummy\n"
            "    for _ in range(n):\n"
            "        fast = fast.next\n"
            "    while fast.next:\n"
            "        fast = fast.next\n"
            "        slow = slow.next\n"
            "    slow.next = slow.next.next\n"
            "    return dummy.next"
        ),
        "lineNotes": [
            {"line": 2, "text": "引入 dummy，确保删除的就是头节点时也有合法前驱"},
            {"line": 4, "text": "fast 先行 n 步，使 fast 与 slow 间距锁定为 n"},
            {"line": 6, "text": "停在 fast.next 为空（最后一个节点），此时 slow 指向待删节点前驱"},
            {"line": 9, "text": "跳过 slow.next 完成 O(1) 删除"},
        ],
        "pitfalls": [
            "不加 dummy 节点直接操作 head，在删除链表唯一节点或删除头节点（n 等于链表长度）时极易空指针崩溃。",
            "while 条件写成 while fast 会让 slow 停在待删节点本身，无法改写前驱的 next。",
        ],
        "anim": {
            "kind": "linked_list",
            "title": "head = 1 -> 2 -> 3 -> 4 -> 5, n = 2",
            "steps": [
                {
                    "line": 3,
                    "desc": "建立哑节点 D，fast 与 slow 均在 D(下标 0)。",
                    "items": ["D", "1", "2", "3", "4", "5"],
                    "pointers": {"slow": 0, "fast": 0},
                    "highlight": [0],
                    "done": [],
                    "vars": {"n": 2},
                },
                {
                    "line": 5,
                    "desc": "fast 先走 n=2 步到节点 2，两指针拉开距离 2。",
                    "items": ["D", "1", "2", "3", "4", "5"],
                    "pointers": {"slow": 0, "fast": 2},
                    "highlight": [0, 2],
                    "done": [],
                    "vars": {"gap": 2},
                },
                {
                    "line": 8,
                    "desc": "同步右移直到 fast 抵达尾节点 5，此时 slow 恰好停在 3（倒数第 3 个）！",
                    "items": ["D", "1", "2", "3", "4", "5"],
                    "pointers": {"slow": 3, "fast": 5},
                    "highlight": [3, 4],
                    "done": [],
                    "vars": {"slow": 3, "target": 4},
                },
                {
                    "line": 9,
                    "desc": "令 3.next = 5 跨过节点 4，返回 dummy.next 得 1->2->3->5。",
                    "items": ["D", "1", "2", "3", "5"],
                    "pointers": {"slow": 3},
                    "highlight": [3, 4],
                    "done": [1, 2, 3, 4],
                    "auxTitle": "已删除",
                    "auxItems": ["Node(4)"],
                    "vars": {"result": "1->2->3->5"},
                },
            ],
        },
    },
    "W02-146 LRU 缓存（重点！）": {
        "lc": "LC 146",
        "title": "LRU 缓存机制",
        "difficulty": "中等",
        "pattern": "哈希表 + 双向链表（手写 O(1) 节点搬移）",
        "intuition": "get/put 都要 O(1)：哈希表负责按 key O(1) 定位节点，双向链表负责 O(1) 把刚访问的节点移到表头，容量满时直接淘汰表尾最久未用节点。",
        "complexity": {"time": "O(1)", "space": "O(C)"},
        "code": (
            "class Node:\n"
            "    def __init__(self, k: int = 0, v: int = 0) -> None:\n"
            "        self.k, self.v = k, v\n"
            "        self.prev = self.next = None\n"
            "\n"
            "class LRUCache:\n"
            "    def __init__(self, capacity: int) -> None:\n"
            "        self.cap, self.mp = capacity, {}\n"
            "        self.head, self.tail = Node(), Node()\n"
            "        self.head.next, self.tail.prev = self.tail, self.head\n"
            "    def _remove(self, x: Node) -> None:\n"
            "        x.prev.next, x.next.prev = x.next, x.prev\n"
            "    def _add_front(self, x: Node) -> None:\n"
            "        x.prev, x.next = self.head, self.head.next\n"
            "        self.head.next.prev = self.head.next = x\n"
            "    def get(self, key: int) -> int:\n"
            "        if key not in self.mp:\n"
            "            return -1\n"
            "        x = self.mp[key]\n"
            "        self._remove(x); self._add_front(x)\n"
            "        return x.v\n"
            "    def put(self, key: int, value: int) -> None:\n"
            "        if key in self.mp:\n"
            "            self._remove(self.mp[key])\n"
            "        x = Node(key, value)\n"
            "        self.mp[key] = x; self._add_front(x)\n"
            "        if len(self.mp) > self.cap:\n"
            "            lru = self.tail.prev; self._remove(lru); del self.mp[lru.k]"
        ),
        "lineNotes": [
            {"line": 3, "text": "节点必须同时存 key！否则淘汰 tail.prev 时不知道要从哈希表删哪个 key"},
            {"line": 9, "text": "head/tail 双哨兵让插入和删除彻底免去 None 判空"},
            {"line": 20, "text": "get 命中也要刷新活跃度：摘下节点并插回表头"},
            {"line": 28, "text": "超容时淘汰 tail.prev，同步清理链表与哈希表"},
        ],
        "pitfalls": [
            "节点只存 val 不存 key，导致淘汰尾部节点时无法 O(1) 删除哈希表里的旧键。",
            "put 更新已存在的 key 时忘记先摘除旧节点（或未刷新到表头），导致链表出现重复节点或错误淘汰。",
        ],
        "anim": {
            "kind": "linked_list",
            "title": "capacity = 2: put(1,1), put(2,2), get(1), put(3,3)",
            "steps": [
                {
                    "line": 26,
                    "desc": "put(1,1) 再 put(2,2)：最新访问的 2 在表头，1 靠表尾。",
                    "items": ["H", "2:2", "1:1", "T"],
                    "pointers": {"MRU": 1, "LRU": 2},
                    "highlight": [1],
                    "done": [],
                    "auxTitle": "哈希表 mp",
                    "auxItems": ["1->N(1)", "2->N(2)"],
                    "vars": {"op": "put(2,2)", "size": 2},
                },
                {
                    "line": 20,
                    "desc": "get(1) 命中返回 1！将 1 摘除并挪到表头，2 退为最久未用。",
                    "items": ["H", "1:1", "2:2", "T"],
                    "pointers": {"MRU": 1, "LRU": 2},
                    "highlight": [1],
                    "done": [1],
                    "auxTitle": "哈希表 mp",
                    "auxItems": ["1->N(1)", "2->N(2)"],
                    "vars": {"op": "get(1)=1"},
                },
                {
                    "line": 26,
                    "desc": "put(3,3) 插入表头，此时 size=3 > cap=2，触发淘汰检查！",
                    "items": ["H", "3:3", "1:1", "2:2", "T"],
                    "pointers": {"MRU": 1, "LRU": 3},
                    "highlight": [1, 3],
                    "done": [],
                    "auxTitle": "哈希表 mp",
                    "auxItems": ["1", "2", "3 (超容!)"],
                    "vars": {"size": 3, "cap": 2},
                },
                {
                    "line": 28,
                    "desc": "摘除 tail.prev(2:2) 并 del mp[2]，缓存恢复为 [3:3, 1:1]。",
                    "items": ["H", "3:3", "1:1", "T"],
                    "pointers": {"MRU": 1, "LRU": 2},
                    "highlight": [1, 2],
                    "done": [1, 2],
                    "auxTitle": "已淘汰",
                    "auxItems": ["key=2 (LRU)"],
                    "vars": {"size": 2, "mp": "{1, 3}"},
                },
            ],
        },
    },
    # =========================================================================
    # W03: 栈 / 单调栈 / 堆 / 区间 / 双指针进阶 (9 problems)
    # =========================================================================
    "W03-20 有效括号": {
        "lc": "LC 20",
        "title": "有效的括号",
        "difficulty": "简单",
        "pattern": "栈匹配最近未闭合左括号",
        "intuition": "嵌套结构天生「后进先出」：遇到左括号时把期待的右括号压栈，遇到右括号只要检查它是不是等于栈顶即可；遍历结束且栈空才算完全合法。",
        "complexity": {"time": "O(N)", "space": "O(N)"},
        "code": (
            "def is_valid(s: str) -> bool:\n"
            "    pairs = {'(': ')', '[': ']', '{': '}'}\n"
            "    stack: list[str] = []\n"
            "    for ch in s:\n"
            "        if ch in pairs:\n"
            "            stack.append(pairs[ch])\n"
            "        elif not stack or stack.pop() != ch:\n"
            "            return False\n"
            "    return not stack"
        ),
        "lineNotes": [
            {"line": 2, "text": "映射表直接存「左括号 -> 期望右括号」，匹配时无需再查表"},
            {"line": 6, "text": "遇到左括号就把对应右括号入栈，等待就近闭合"},
            {"line": 7, "text": "右括号先判栈非空再 pop，防止空栈异常"},
            {"line": 9, "text": "必须检查栈已清空，拦截只有左括号如 '((' 的情况"},
        ],
        "pitfalls": [
            "遇到右括号直接 stack.pop() 而未检查 stack 是否为空，输入 ']' 会报 IndexError。",
            "循环结束后直接 return True，会误判 '((' 为合法。",
        ],
        "anim": {
            "kind": "stack_heap",
            "title": 's = "({[]})"',
            "steps": [
                {
                    "line": 6,
                    "desc": '读取 "(" 与 "{"，依次将期望闭合符 ")", "}" 压栈。',
                    "items": ["(", "{", "[", "]", "}", ")"],
                    "pointers": {"i": 1},
                    "highlight": [0, 1],
                    "done": [],
                    "auxTitle": "栈 stack（期望右括号）",
                    "auxItems": [")", "}"],
                    "vars": {"ch": "{"},
                },
                {
                    "line": 6,
                    "desc": '读取 "["，将 "]" 压入栈顶。',
                    "items": ["(", "{", "[", "]", "}", ")"],
                    "pointers": {"i": 2},
                    "highlight": [2],
                    "done": [],
                    "auxTitle": "栈 stack（期望右括号）",
                    "auxItems": [")", "}", "]"],
                    "vars": {"ch": "["},
                },
                {
                    "line": 7,
                    "desc": '读取 "]" 与栈顶 "]" 匹配弹出；接着 "}" 与栈顶匹配弹出。',
                    "items": ["(", "{", "[", "]", "}", ")"],
                    "pointers": {"i": 4},
                    "highlight": [3, 4],
                    "done": [1, 2, 3, 4],
                    "auxTitle": "栈 stack（期望右括号）",
                    "auxItems": [")"],
                    "vars": {"pop": "}"},
                },
                {
                    "line": 9,
                    "desc": '读取 ")" 与栈顶匹配弹出，遍历结束且栈为空，返回 True！',
                    "items": ["(", "{", "[", "]", "}", ")"],
                    "pointers": {"i": 5},
                    "highlight": [5],
                    "done": [0, 1, 2, 3, 4, 5],
                    "auxTitle": "栈 stack",
                    "auxItems": [],
                    "vars": {"ans": True},
                },
            ],
        },
    },
    "W03-155 最小栈": {
        "lc": "LC 155",
        "title": "最小栈",
        "difficulty": "中等",
        "pattern": "同步辅助最小值栈",
        "intuition": "如果只用一个变量存最小值，一旦最小值被 pop 出去就不知道次小值是多少。用一个同步辅助栈 min_st，每个位置存「截至当前栈深的历史最小值」，push/pop/getMin 全程 O(1)。",
        "complexity": {"time": "O(1)", "space": "O(N)"},
        "code": (
            "class MinStack:\n"
            "    def __init__(self) -> None:\n"
            "        self.st: list[int] = []\n"
            "        self.min_st: list[int] = []\n"
            "\n"
            "    def push(self, val: int) -> None:\n"
            "        self.st.append(val)\n"
            "        cur_min = val if not self.min_st else min(val, self.min_st[-1])\n"
            "        self.min_st.append(cur_min)\n"
            "\n"
            "    def pop(self) -> None:\n"
            "        self.st.pop()\n"
            "        self.min_st.pop()\n"
            "\n"
            "    def top(self) -> int:\n"
            "        return self.st[-1]\n"
            "\n"
            "    def get_min(self) -> int:\n"
            "        return self.min_st[-1]"
        ),
        "lineNotes": [
            {"line": 4, "text": "min_st 与主栈 st 始终等高，栈顶即当前整个栈的最小值"},
            {"line": 8, "text": "压入新值时，记录新值与上一个历史最小值的较小者"},
            {"line": 12, "text": "同步出栈，瞬间回退到上一层的历史最小值"},
            {"line": 19, "text": "get_min 直接 O(1) 读取 min_st[-1]"},
        ],
        "pitfalls": [
            "若优化成仅在 val < min_st[-1] 时才压入辅助栈，遇到重复最小值（连续 push 0, 0 再 pop 一次）必须用 <= 而不是 <，否则 pop 会把最小值提前弹空。",
            "忘记处理 min_st 初始为空的情况会导致 self.min_st[-1] 越界。",
        ],
        "anim": {
            "kind": "stack_heap",
            "title": "操作序列: push(-2), push(0), push(-3), getMin, pop, getMin",
            "steps": [
                {
                    "line": 9,
                    "desc": "push(-2) 再 push(0)：主栈 [-2, 0]，min_st 同步记录 [-2, -2]。",
                    "items": ["push(-2)", "push(0)", "push(-3)", "getMin", "pop", "getMin"],
                    "pointers": {"op": 1},
                    "highlight": [0, 1],
                    "done": [0, 1],
                    "auxTitle": "主栈 | 最小栈",
                    "auxItems": ["-2 | -2", "0 | -2"],
                    "vars": {"min": -2},
                },
                {
                    "line": 9,
                    "desc": "push(-3)：-3 < -2 刷新最小值，min_st 栈顶压入 -3。",
                    "items": ["push(-2)", "push(0)", "push(-3)", "getMin", "pop", "getMin"],
                    "pointers": {"op": 2},
                    "highlight": [2],
                    "done": [0, 1, 2],
                    "auxTitle": "主栈 | 最小栈",
                    "auxItems": ["-2 | -2", "0 | -2", "-3 | -3"],
                    "vars": {"min": -3},
                },
                {
                    "line": 19,
                    "desc": "getMin() 返回 min_st[-1] = -3；随后 pop() 同步弹出两栈栈顶。",
                    "items": ["push(-2)", "push(0)", "push(-3)", "getMin", "pop", "getMin"],
                    "pointers": {"op": 4},
                    "highlight": [3, 4],
                    "done": [0, 1, 2, 3, 4],
                    "auxTitle": "主栈 | 最小栈",
                    "auxItems": ["-2 | -2", "0 | -2"],
                    "vars": {"popped": -3, "min": -2},
                },
                {
                    "line": 19,
                    "desc": "再次 getMin() 直接返回 min_st[-1] = -2，全程 O(1)！",
                    "items": ["push(-2)", "push(0)", "push(-3)", "getMin", "pop", "getMin"],
                    "pointers": {"op": 5},
                    "highlight": [5],
                    "done": [0, 1, 2, 3, 4, 5],
                    "auxTitle": "主栈 | 最小栈",
                    "auxItems": ["-2 | -2", "0 | -2"],
                    "vars": {"getMin": -2},
                },
            ],
        },
    },
    "W03-394 字符串解码": {
        "lc": "LC 394",
        "title": "字符串解码",
        "difficulty": "中等",
        "pattern": "状态压栈处理嵌套括号",
        "intuition": "括号可以多层嵌套（如 3[a2[c]]）。遇到 '[' 就把当前外层的「前缀字符串 + 倍数 k」一起压栈保存现场并重置；遇到 ']' 弹栈拼回 prev + cur * k 即可。",
        "complexity": {"time": "O(N + 输出长度)", "space": "O(输出长度)"},
        "code": (
            "def decode_string(s: str) -> str:\n"
            "    stack: list[tuple[str, int]] = []\n"
            "    cur, num = '', 0\n"
            "    for ch in s:\n"
            "        if ch.isdigit():\n"
            "            num = num * 10 + int(ch)\n"
            "        elif ch == '[':\n"
            "            stack.append((cur, num))\n"
            "            cur, num = '', 0\n"
            "        elif ch == ']':\n"
            "            prev, k = stack.pop()\n"
            "            cur = prev + cur * k\n"
            "        else:\n"
            "            cur += ch\n"
            "    return cur"
        ),
        "lineNotes": [
            {"line": 6, "text": "倍数可能是多位数（如 12[a]），必须按十进制累加 num"},
            {"line": 8, "text": "进入内层括号前，把外层已拼好的 cur 和当前倍数 num 打包压栈"},
            {"line": 9, "text": "清零 cur 和 num，专心收集括号内的子串"},
            {"line": 12, "text": "闭合时弹出外层现场，按 prev + cur * k 还原并继续向上合并"},
        ],
        "pitfalls": [
            "把数字当成单字符 int(ch) 处理，遇到 100[leetcode] 直接算错倍数。",
            "压栈后忘记将 cur 和 num 重置为空和 0，会导致外层字符被重复翻倍。",
        ],
        "anim": {
            "kind": "stack_heap",
            "title": 's = "3[a2[c]]"',
            "steps": [
                {
                    "line": 8,
                    "desc": '读到 "3" 后遇 "["，压栈 ("", 3) 并重置 cur="", num=0。',
                    "items": ["3", "[", "a", "2", "[", "c", "]", "]"],
                    "pointers": {"i": 1},
                    "highlight": [0, 1],
                    "done": [],
                    "auxTitle": "现场栈 stack",
                    "auxItems": ['("", 3)'],
                    "vars": {"cur": "", "num": 0},
                },
                {
                    "line": 8,
                    "desc": '收集 cur="a"、num=2，遇第二个 "["，压栈 ("a", 2) 并重置。',
                    "items": ["3", "[", "a", "2", "[", "c", "]", "]"],
                    "pointers": {"i": 4},
                    "highlight": [2, 3, 4],
                    "done": [],
                    "auxTitle": "现场栈 stack",
                    "auxItems": ['("", 3)', '("a", 2)'],
                    "vars": {"cur": "", "num": 0},
                },
                {
                    "line": 12,
                    "desc": '读到 "c" 后遇 "]"，弹出 ("a", 2)，拼成 cur = "a" + "c"*2 = "acc"。',
                    "items": ["3", "[", "a", "2", "[", "c", "]", "]"],
                    "pointers": {"i": 6},
                    "highlight": [5, 6],
                    "done": [4, 5, 6],
                    "auxTitle": "现场栈 stack",
                    "auxItems": ['("", 3)'],
                    "vars": {"cur": "acc"},
                },
                {
                    "line": 12,
                    "desc": '遇最外层 "]"，弹出 ("", 3)，拼成 cur = "" + "acc"*3 = "accaccacc"！',
                    "items": ["3", "[", "a", "2", "[", "c", "]", "]"],
                    "pointers": {"i": 7},
                    "highlight": [7],
                    "done": [0, 1, 2, 3, 4, 5, 6, 7],
                    "auxTitle": "最终结果",
                    "auxItems": ["accaccacc"],
                    "vars": {"cur": "accaccacc"},
                },
            ],
        },
    },
    "W03-739 每日温度": {
        "lc": "LC 739",
        "title": "每日温度",
        "difficulty": "中等",
        "pattern": "单调递减栈找右侧首个更大元素",
        "intuition": "栈里存放「还没等到更热天气的日期下标」，栈内温度从底到顶严格递减。一旦今天温度更高，就能一口气结算栈顶所有比今天冷的日期，天数差即 i - prev。",
        "complexity": {"time": "O(N)", "space": "O(N)"},
        "code": (
            "def daily_temperatures(temps: list[int]) -> list[int]:\n"
            "    ans = [0] * len(temps)\n"
            "    stack: list[int] = []\n"
            "    for i, t in enumerate(temps):\n"
            "        while stack and temps[stack[-1]] < t:\n"
            "            prev = stack.pop()\n"
            "            ans[prev] = i - prev\n"
            "        stack.append(i)\n"
            "    return ans"
        ),
        "lineNotes": [
            {"line": 2, "text": "默认填 0，遍历完仍留在栈里的日期自然就是 0（未来不再更热）"},
            {"line": 3, "text": "栈里存下标而非温度值，方便计算等待天数 i - prev"},
            {"line": 5, "text": "严格小于 < 才弹栈，保证温度相等时不算「更高温度」"},
            {"line": 7, "text": "每个下标最多入栈一次、出栈一次，均摊总时间 O(N)"},
        ],
        "pitfalls": [
            "条件误写成 <= 会把气温相同的下一天算成更暖和。",
            "栈里直接存温度而不是下标，弹出时就没法算相隔多少天。",
        ],
        "anim": {
            "kind": "stack_heap",
            "title": "temps = [73, 74, 75, 71, 69, 72]",
            "steps": [
                {
                    "line": 8,
                    "desc": "i=0(73) 入栈；i=1(74) > 73，弹出 0 得 ans[0]=1，1 入栈。",
                    "items": ["73", "74", "75", "71", "69", "72"],
                    "pointers": {"i": 1},
                    "highlight": [0, 1],
                    "done": [0],
                    "auxTitle": "单调递减栈 (下标:温度)",
                    "auxItems": ["1:74"],
                    "vars": {"ans": "[1,0,0,0,0,0]"},
                },
                {
                    "line": 7,
                    "desc": "i=2(75) > 74，弹出 1 得 ans[1]=1，2 入栈。",
                    "items": ["73", "74", "75", "71", "69", "72"],
                    "pointers": {"i": 2},
                    "highlight": [1, 2],
                    "done": [0, 1],
                    "auxTitle": "单调递减栈 (下标:温度)",
                    "auxItems": ["2:75"],
                    "vars": {"ans": "[1,1,0,0,0,0]"},
                },
                {
                    "line": 8,
                    "desc": "i=3(71)、i=4(69) 依次降温，不弹栈，直接入栈维持递减。",
                    "items": ["73", "74", "75", "71", "69", "72"],
                    "pointers": {"i": 4},
                    "highlight": [3, 4],
                    "done": [0, 1],
                    "auxTitle": "单调递减栈 (下标:温度)",
                    "auxItems": ["2:75", "3:71", "4:69"],
                    "vars": {"ans": "[1,1,0,0,0,0]"},
                },
                {
                    "line": 7,
                    "desc": "i=5(72) 连续弹出 4(69) 和 3(71)！结算 ans[4]=1, ans[3]=2，75 留栈为 0。",
                    "items": ["73", "74", "75", "71", "69", "72"],
                    "pointers": {"i": 5},
                    "highlight": [3, 4, 5],
                    "done": [0, 1, 3, 4],
                    "auxTitle": "单调递减栈 (下标:温度)",
                    "auxItems": ["2:75", "5:72"],
                    "vars": {"ans": "[1,1,0,2,1,0]"},
                },
            ],
        },
    },
    "W03-239 滑动窗口最大值": {
        "lc": "LC 239",
        "title": "滑动窗口最大值",
        "difficulty": "困难",
        "pattern": "单调递减双端队列（Monotonic Deque）",
        "intuition": "如果窗口里出现一个「更晚进来且更大」的元素，那前面比它小的元素永远不可能再成为最大值，直接从队尾淘汰；队头则检查是否滑出窗口左边界，始终保持队头是当前窗口最大值。",
        "complexity": {"time": "O(N)", "space": "O(K)"},
        "code": (
            "from collections import deque\n"
            "\n"
            "def max_sliding_window(nums: list[int], k: int) -> list[int]:\n"
            "    dq: deque[int] = deque()\n"
            "    res: list[int] = []\n"
            "    for i, x in enumerate(nums):\n"
            "        while dq and nums[dq[-1]] <= x:\n"
            "            dq.pop()\n"
            "        dq.append(i)\n"
            "        if dq[0] <= i - k:\n"
            "            dq.popleft()\n"
            "        if i >= k - 1:\n"
            "            res.append(nums[dq[0]])\n"
            "    return res"
        ),
        "lineNotes": [
            {"line": 4, "text": "dq 存元素下标，对应数值从队头到队尾严格递减"},
            {"line": 7, "text": "新元素入队前，踢掉队尾所有 <= x 的无用旧元素"},
            {"line": 10, "text": "队头下标 <= i - k 说明已滑出窗口左侧，从队头移除"},
            {"line": 12, "text": "窗口形成后（i >= k - 1），队头就是当前窗口最大值"},
        ],
        "pitfalls": [
            "队列里存值不存下标，滑出窗口时无法准确判断队头是不是刚刚离开窗口的那个元素。",
            "忘记在 i >= k - 1 之后才收集答案，会把前 k-1 个不满窗口的中间状态也写进结果。",
        ],
        "anim": {
            "kind": "array_ptr",
            "title": "nums = [1, 3, -1, -3, 5, 3], k = 3",
            "steps": [
                {
                    "line": 13,
                    "desc": "i=0..2：3 踢掉 1，-1 入队；首个窗口 [0..2] 形成，队头 3 为最大值。",
                    "items": ["1", "3", "-1", "-3", "5", "3"],
                    "pointers": {"i": 2},
                    "highlight": [1],
                    "done": [],
                    "window": [0, 2],
                    "auxTitle": "单调队列 dq (下标:值)",
                    "auxItems": ["1:3", "2:-1"],
                    "vars": {"res": "[3]"},
                },
                {
                    "line": 13,
                    "desc": "i=3(-3)：队头 1 仍在窗口 [1..3] 内，-3 入队尾，最大值仍为 3。",
                    "items": ["1", "3", "-1", "-3", "5", "3"],
                    "pointers": {"i": 3},
                    "highlight": [1, 3],
                    "done": [],
                    "window": [1, 3],
                    "auxTitle": "单调队列 dq (下标:值)",
                    "auxItems": ["1:3", "2:-1", "3:-3"],
                    "vars": {"res": "[3, 3]"},
                },
                {
                    "line": 8,
                    "desc": "i=4(5)：5 把队尾 -3, -1, 3 全部清空！窗口 [2..4] 最大值更新为 5。",
                    "items": ["1", "3", "-1", "-3", "5", "3"],
                    "pointers": {"i": 4},
                    "highlight": [4],
                    "done": [4],
                    "window": [2, 4],
                    "auxTitle": "单调队列 dq (下标:值)",
                    "auxItems": ["4:5"],
                    "vars": {"res": "[3, 3, 5]"},
                },
                {
                    "line": 14,
                    "desc": "i=5(3)：3 < 5 直接入队尾，窗口 [3..5] 队头仍为 5，返回 [3, 3, 5, 5]。",
                    "items": ["1", "3", "-1", "-3", "5", "3"],
                    "pointers": {"i": 5},
                    "highlight": [4, 5],
                    "done": [4],
                    "window": [3, 5],
                    "auxTitle": "单调队列 dq (下标:值)",
                    "auxItems": ["4:5", "5:3"],
                    "vars": {"res": "[3, 3, 5, 5]"},
                },
            ],
        },
    },
    "W03-215 数组第 K 大元素": {
        "lc": "LC 215",
        "title": "数组中的第 K 个最大元素",
        "difficulty": "中等",
        "pattern": "大小为 K 的最小堆（Top-K 守门员）",
        "intuition": "维护一个容量固定为 K 的最小堆：堆里始终保存目前见过的最大的 K 个数，而堆顶就是这 K 个数里最小的那个——遍历完整个数组后，堆顶正好是第 K 大元素。",
        "complexity": {"time": "O(N log K)", "space": "O(K)"},
        "code": (
            "import heapq\n"
            "\n"
            "def find_kth_largest(nums: list[int], k: int) -> int:\n"
            "    heap: list[int] = []\n"
            "    for x in nums:\n"
            "        if len(heap) < k:\n"
            "            heapq.heappush(heap, x)\n"
            "        elif x > heap[0]:\n"
            "            heapq.heapreplace(heap, x)\n"
            "    return heap[0]"
        ),
        "lineNotes": [
            {"line": 4, "text": "Python 的 heapq 默认是最小堆，堆顶 heap[0] 最小"},
            {"line": 6, "text": "堆未满 K 个时直接压入"},
            {"line": 8, "text": "只有比堆顶「守门员」更大的数才有资格踢掉堆顶进入 Top-K"},
            {"line": 10, "text": "遍历结束，大小为 K 的最小堆堆顶即为第 K 大"},
        ],
        "pitfalls": [
            "求第 K 大却误建大小为 K 的最大堆，导致把最大的数先弹掉了（第 K 大用最小堆，第 K 小用最大堆）。",
            "面试常追问 O(N) 期望时间做法：快速选择（Quickselect），注意必须随机选 pivot 并做三路划分以防大量重复元素退化到 O(N²)。",
        ],
        "anim": {
            "kind": "stack_heap",
            "title": "nums = [3, 2, 1, 5, 6, 4], k = 2",
            "steps": [
                {
                    "line": 7,
                    "desc": "前两个元素 3, 2 直接入堆，最小堆 heap = [2, 3]，堆顶守门员=2。",
                    "items": ["3", "2", "1", "5", "6", "4"],
                    "pointers": {"i": 1},
                    "highlight": [0, 1],
                    "done": [],
                    "auxTitle": "最小堆 heap (cap=2)",
                    "auxItems": ["top:2", "3"],
                    "vars": {"k": 2, "top": 2},
                },
                {
                    "line": 8,
                    "desc": "i=2(1)：1 <= 堆顶 2，不够格进入 Top-2，直接忽略。",
                    "items": ["3", "2", "1", "5", "6", "4"],
                    "pointers": {"i": 2},
                    "highlight": [2],
                    "done": [],
                    "auxTitle": "最小堆 heap (cap=2)",
                    "auxItems": ["top:2", "3"],
                    "vars": {"x": 1, "top": 2},
                },
                {
                    "line": 9,
                    "desc": "i=3(5) 踢掉 2 得 [3, 5]；i=4(6) 踢掉 3 得 [5, 6]，堆顶升至 5。",
                    "items": ["3", "2", "1", "5", "6", "4"],
                    "pointers": {"i": 4},
                    "highlight": [3, 4],
                    "done": [3, 4],
                    "auxTitle": "最小堆 heap (cap=2)",
                    "auxItems": ["top:5", "6"],
                    "vars": {"x": 6, "top": 5},
                },
                {
                    "line": 10,
                    "desc": "i=5(4) <= 5 忽略，遍历结束返回堆顶 heap[0] = 5！",
                    "items": ["3", "2", "1", "5", "6", "4"],
                    "pointers": {"i": 5},
                    "highlight": [5],
                    "done": [3, 4],
                    "auxTitle": "最小堆 heap (cap=2)",
                    "auxItems": ["top:5", "6"],
                    "vars": {"ans": 5},
                },
            ],
        },
    },
    "W03-347 前 K 个高频元素": {
        "lc": "LC 347",
        "title": "前 K 个高频元素",
        "difficulty": "中等",
        "pattern": "频次统计 + 大小为 K 的最小堆",
        "intuition": "先用 Counter 一次扫完统计每个数的出现次数，再把 (freq, num) 放进容量为 K 的最小堆里淘汰低频元素，最后堆里剩下的 K 个数就是最高频的前 K 个。",
        "complexity": {"time": "O(N log K)", "space": "O(N)"},
        "code": (
            "from collections import Counter\n"
            "import heapq\n"
            "\n"
            "def top_k_frequent(nums: list[int], k: int) -> list[int]:\n"
            "    freq = Counter(nums)\n"
            "    heap: list[tuple[int, int]] = []\n"
            "    for num, cnt in freq.items():\n"
            "        if len(heap) < k:\n"
            "            heapq.heappush(heap, (cnt, num))\n"
            "        elif cnt > heap[0][0]:\n"
            "            heapq.heapreplace(heap, (cnt, num))\n"
            "    return [num for _, num in heap]"
        ),
        "lineNotes": [
            {"line": 5, "text": "O(N) 统计所有数字的出现频次"},
            {"line": 9, "text": "元组把频次 cnt 放在第一维，让堆按频次比较大小"},
            {"line": 10, "text": "只保留频次最高的 K 个元素，复杂度优于整体排序的 O(N log N)"},
            {"line": 12, "text": "提取堆中所有数字（题目允许任意顺序返回）"},
        ],
        "pitfalls": [
            "元组写成 (num, cnt) 会按数字大小而不是按频次排序。",
            "面试官若要求严格 O(N) 时间，可改用「桶排序」：建长度为 len(nums)+1 的桶，按频次当下标从高到低收集前 K 个。",
        ],
        "anim": {
            "kind": "stack_heap",
            "title": "nums = [1, 1, 1, 2, 2, 3], k = 2",
            "steps": [
                {
                    "line": 5,
                    "desc": "Counter 统计频次：{1: 3, 2: 2, 3: 1}。",
                    "items": ["1", "1", "1", "2", "2", "3"],
                    "pointers": {},
                    "highlight": [0, 1, 2, 3, 4, 5],
                    "done": [],
                    "auxTitle": "频次表 freq",
                    "auxItems": ["1:3次", "2:2次", "3:1次"],
                    "vars": {"k": 2},
                },
                {
                    "line": 9,
                    "desc": "压入 (3, 1) 与 (2, 2)，堆已满 k=2，堆顶为低频守门员 (2, 2)。",
                    "items": ["1:3次", "2:2次", "3:1次"],
                    "pointers": {"i": 1},
                    "highlight": [0, 1],
                    "done": [],
                    "auxTitle": "最小堆 heap (cnt, num)",
                    "auxItems": ["top:(2,2)", "(3,1)"],
                    "vars": {"size": 2},
                },
                {
                    "line": 10,
                    "desc": "检查 3:1次，cnt=1 <= 堆顶频次 2，不替换。",
                    "items": ["1:3次", "2:2次", "3:1次"],
                    "pointers": {"i": 2},
                    "highlight": [2],
                    "done": [],
                    "auxTitle": "最小堆 heap (cnt, num)",
                    "auxItems": ["top:(2,2)", "(3,1)"],
                    "vars": {"cnt": 1, "top_cnt": 2},
                },
                {
                    "line": 12,
                    "desc": "提取堆中数字，返回前 2 高频元素 [2, 1]！",
                    "items": ["1:3次", "2:2次", "3:1次"],
                    "pointers": {},
                    "highlight": [0, 1],
                    "done": [0, 1],
                    "auxTitle": "返回值",
                    "auxItems": ["2", "1"],
                    "vars": {"ans": "[2, 1]"},
                },
            ],
        },
    },
    "W03-56 合并区间": {
        "lc": "LC 56",
        "title": "合并区间",
        "difficulty": "中等",
        "pattern": "按左端点排序 + 贪心合并右端点",
        "intuition": "把区间按起点升序排列后，能合并的重叠区间一定紧紧挨在一起。只需看当前区间起点是否 <= 结果集最后一个区间的终点：重叠就取两者的较大右端点，否则新开区间。",
        "complexity": {"time": "O(N log N)", "space": "O(N)"},
        "code": (
            "def merge(intervals: list[list[int]]) -> list[list[int]]:\n"
            "    intervals.sort(key=lambda x: x[0])\n"
            "    merged: list[list[int]] = []\n"
            "    for start, end in intervals:\n"
            "        if not merged or start > merged[-1][1]:\n"
            "            merged.append([start, end])\n"
            "        else:\n"
            "            merged[-1][1] = max(merged[-1][1], end)\n"
            "    return merged"
        ),
        "lineNotes": [
            {"line": 2, "text": "按左端点升序排序，保证可能重叠的区间连续出现"},
            {"line": 5, "text": "结果为空或当前左端点严格大于上一个右端点，无重叠直接追加"},
            {"line": 8, "text": "有重叠时必须取 max，防止大区间包住小区间的场景把右端点改小"},
            {"line": 9, "text": "返回合并后的有序无重叠区间列表"},
        ],
        "pitfalls": [
            "合并右端点时直接赋值 merged[-1][1] = end 而漏掉 max()，遇到 [1, 10] 和 [2, 3] 会错误缩成 [1, 3]。",
            "区间端点恰好相等如 [1, 4] 和 [4, 5] 属于重叠区间，必须合并为 [1, 5]，所以无重叠判断是严格大于 >。",
        ],
        "anim": {
            "kind": "array_ptr",
            "title": "排序后 intervals = [[1,3], [2,6], [8,10], [15,18]]",
            "steps": [
                {
                    "line": 6,
                    "desc": "放入首个区间 [1, 3]。",
                    "items": ["[1,3]", "[2,6]", "[8,10]", "[15,18]"],
                    "pointers": {"i": 0},
                    "highlight": [0],
                    "done": [0],
                    "auxTitle": "已合并 merged",
                    "auxItems": ["[1, 3]"],
                    "vars": {"start": 1, "end": 3},
                },
                {
                    "line": 8,
                    "desc": "[2, 6] 的起点 2 <= 3 重叠！更新右端点 max(3, 6)=6 -> [1, 6]。",
                    "items": ["[1,3]", "[2,6]", "[8,10]", "[15,18]"],
                    "pointers": {"i": 1},
                    "highlight": [1],
                    "done": [0, 1],
                    "auxTitle": "已合并 merged",
                    "auxItems": ["[1, 6]"],
                    "vars": {"start": 2, "end": 6},
                },
                {
                    "line": 6,
                    "desc": "[8, 10] 的起点 8 > 6 不重叠，新开区间 [8, 10]。",
                    "items": ["[1,3]", "[2,6]", "[8,10]", "[15,18]"],
                    "pointers": {"i": 2},
                    "highlight": [2],
                    "done": [0, 1, 2],
                    "auxTitle": "已合并 merged",
                    "auxItems": ["[1, 6]", "[8, 10]"],
                    "vars": {"start": 8, "end": 10},
                },
                {
                    "line": 9,
                    "desc": "[15, 18] 的起点 15 > 10 不重叠，新开区间，最终返回 3 段！",
                    "items": ["[1,3]", "[2,6]", "[8,10]", "[15,18]"],
                    "pointers": {"i": 3},
                    "highlight": [3],
                    "done": [0, 1, 2, 3],
                    "auxTitle": "已合并 merged",
                    "auxItems": ["[1, 6]", "[8, 10]", "[15, 18]"],
                    "vars": {"count": 3},
                },
            ],
        },
    },
    "W03-42 接雨水": {
        "lc": "LC 42",
        "title": "接雨水",
        "difficulty": "困难",
        "pattern": "相向双指针维护左右最高墙",
        "intuition": "每个格子的蓄水量等于 min(左侧最高墙, 右侧最高墙) - 自身高度。双指针向中间收缩时，如果 left_max <= right_max，左指针的短板一定已被 left_max 锁死，可直接按列结算并右移！",
        "complexity": {"time": "O(N)", "space": "O(1)"},
        "code": (
            "def trap(height: list[int]) -> int:\n"
            "    l, r = 0, len(height) - 1\n"
            "    l_max = r_max = water = 0\n"
            "    while l < r:\n"
            "        l_max = max(l_max, height[l])\n"
            "        r_max = max(r_max, height[r])\n"
            "        if l_max <= r_max:\n"
            "            water += l_max - height[l]\n"
            "            l += 1\n"
            "        else:\n"
            "            water += r_max - height[r]\n"
            "            r -= 1\n"
            "    return water"
        ),
        "lineNotes": [
            {"line": 5, "text": "实时更新左右两侧目前已扫描过的最高柱子"},
            {"line": 7, "text": "l_max <= r_max 时，右侧必有 >= l_max 的高墙兜底，左边蓄水由 l_max 唯一决定"},
            {"line": 8, "text": "按列累加左指针当前格子的雨水量并右移 l"},
            {"line": 11, "text": "对称地，右侧较矮时按 r_max 结算右指针并左移 r"},
        ],
        "pitfalls": [
            "面试常追问单调栈解法与双指针解法的区别：双指针「按列」算、空间 O(1)；单调递减栈「按行（凹槽层）」算、空间 O(N)，二者时间都是 O(N)。",
            "空数组或长度 <= 2 时循环直接跳过返回 0，不会越界。",
        ],
        "anim": {
            "kind": "array_ptr",
            "title": "height = [0, 1, 0, 2, 1, 0, 1, 3, 2]",
            "steps": [
                {
                    "line": 8,
                    "desc": "L=0(0), R=8(2)：l_max=0 <= r_max=2，结算 L=0(+0)，L->1(1) 再(+0)，L->2(0)。",
                    "items": ["0", "1", "0", "2", "1", "0", "1", "3", "2"],
                    "pointers": {"L": 2, "R": 8},
                    "highlight": [2],
                    "done": [0, 1],
                    "vars": {"l_max": 1, "r_max": 2, "water": 0},
                },
                {
                    "line": 8,
                    "desc": "L=2(0)：l_max=1 <= r_max=2，该列蓄水 1-0 = 1！water=1，L->3(2)。",
                    "items": ["0", "1", "0", "2", "1", "0", "1", "3", "2"],
                    "pointers": {"L": 3, "R": 8},
                    "highlight": [2, 3],
                    "done": [0, 1, 2],
                    "auxTitle": "蓄水明细",
                    "auxItems": ["idx2:+1"],
                    "vars": {"l_max": 2, "r_max": 2, "water": 1},
                },
                {
                    "line": 8,
                    "desc": "L=3(2) (+0), L=4(1) (+1), L=5(0) (+2), L=6(1) (+1)，右侧一直有高墙 2/3 托底！",
                    "items": ["0", "1", "0", "2", "1", "0", "1", "3", "2"],
                    "pointers": {"L": 6, "R": 8},
                    "highlight": [4, 5, 6],
                    "done": [0, 1, 2, 3, 4, 5, 6],
                    "auxTitle": "蓄水明细",
                    "auxItems": ["idx2:+1", "idx4:+1", "idx5:+2", "idx6:+1"],
                    "vars": {"l_max": 2, "r_max": 2, "water": 5},
                },
                {
                    "line": 13,
                    "desc": "L=7(3) 时 l_max=3 > r_max=2，结算 R=8(+0) 后相遇，总雨水量 = 5！",
                    "items": ["0", "1", "0", "2", "1", "0", "1", "3", "2"],
                    "pointers": {"L": 7, "R": 7},
                    "highlight": [7],
                    "done": [0, 1, 2, 3, 4, 5, 6, 7, 8],
                    "auxTitle": "总蓄水量",
                    "auxItems": ["water = 5"],
                    "vars": {"water": 5},
                },
            ],
        },
    },
    # =========================================================================
    # W04: 二叉树基础与高频变形 + 两数相加 (10 problems)
    # =========================================================================
    "W04-94 中序遍历": {
        "lc": "LC 94",
        "title": "二叉树的中序遍历",
        "difficulty": "简单",
        "pattern": "显式栈模拟左-根-右遍历",
        "intuition": "中序遍历顺序是「左 -> 根 -> 右」。迭代法用栈模拟递归：只要当前节点不空就一路向左压栈，走到底了再弹栈记录根节点并转向它的右子树。",
        "complexity": {"time": "O(N)", "space": "O(H)"},
        "code": (
            "def inorder_traversal(root: TreeNode | None) -> list[int]:\n"
            "    res: list[int] = []\n"
            "    stack: list[TreeNode] = []\n"
            "    cur = root\n"
            "    while cur or stack:\n"
            "        while cur:\n"
            "            stack.append(cur)\n"
            "            cur = cur.left\n"
            "        cur = stack.pop()\n"
            "        res.append(cur.val)\n"
            "        cur = cur.right\n"
            "    return res"
        ),
        "lineNotes": [
            {"line": 5, "text": "只要还有未探测分支（cur）或待回溯祖先（stack）就继续循环"},
            {"line": 7, "text": "把整条最左链压入栈，延迟访问根节点"},
            {"line": 9, "text": "左侧走空后弹出栈顶并写入结果，实现「左 -> 根」"},
            {"line": 11, "text": "转向右子树重复同样逻辑，完成「-> 右」"},
        ],
        "pitfalls": [
            "面试常要求写迭代版而非 3 行递归版，用来考察对调用栈机制的理解。",
            "外层 while 条件漏写 or stack，在 cur 走到空叶节点时会提前终止循环。",
        ],
        "anim": {
            "kind": "tree",
            "title": "树 = [1, 2, 3, 4, 5]",
            "steps": [
                {
                    "line": 7,
                    "desc": "从根 1 一路向左压栈：1 -> 2 -> 4，直到 4.left 为 None。",
                    "nodes": ["1", "2", "3", "4", "5", None, None],
                    "highlight": [0, 1, 3],
                    "done": [],
                    "auxTitle": "栈 stack",
                    "auxItems": ["1", "2", "4"],
                    "vars": {"res": "[]"},
                },
                {
                    "line": 10,
                    "desc": "弹出 4 记录；4 无右子，再弹出 2 记录并转向 2.right(5)。",
                    "nodes": ["1", "2", "3", "4", "5", None, None],
                    "highlight": [1, 4],
                    "done": [3, 1],
                    "auxTitle": "栈 stack",
                    "auxItems": ["1"],
                    "vars": {"res": "[4, 2]"},
                },
                {
                    "line": 10,
                    "desc": "压入并弹出 5；再弹出根 1 记录，转向 1.right(3)。",
                    "nodes": ["1", "2", "3", "4", "5", None, None],
                    "highlight": [0, 2],
                    "done": [3, 1, 4, 0],
                    "auxTitle": "栈 stack",
                    "auxItems": [],
                    "vars": {"res": "[4, 2, 5, 1]"},
                },
                {
                    "line": 12,
                    "desc": "压入并弹出 3，cur 为空且栈空，返回中序结果 [4, 2, 5, 1, 3]！",
                    "nodes": ["1", "2", "3", "4", "5", None, None],
                    "highlight": [2],
                    "done": [0, 1, 2, 3, 4],
                    "auxTitle": "中序输出 res",
                    "auxItems": ["4", "2", "5", "1", "3"],
                    "vars": {"res": "[4, 2, 5, 1, 3]"},
                },
            ],
        },
    },
    "W04-104 最大深度": {
        "lc": "LC 104",
        "title": "二叉树的最大深度",
        "difficulty": "简单",
        "pattern": "后序 DFS 分治汇总",
        "intuition": "整棵树的最大深度，等于左子树最大深度与右子树最大深度的较大值再加上根节点本身这一层（+1），空树深度为 0。",
        "complexity": {"time": "O(N)", "space": "O(H)"},
        "code": (
            "def max_depth(root: TreeNode | None) -> int:\n"
            "    if not root:\n"
            "        return 0\n"
            "    left_d = max_depth(root.left)\n"
            "    right_d = max_depth(root.right)\n"
            "    return max(left_d, right_d) + 1"
        ),
        "lineNotes": [
            {"line": 2, "text": "递归出口：空节点贡献深度 0"},
            {"line": 4, "text": "递归求左子树最大深度"},
            {"line": 5, "text": "递归求右子树最大深度"},
            {"line": 6, "text": "取左右较深者加 1 向上返回"},
        ],
        "pitfalls": [
            "空树返回 0，单节点树返回 1（节点数深度），不要和「边数高度」混淆。",
            "极端退化成链表的树深达 10^4 时递归可能触及栈深上限，可改用 BFS 层序计数。",
        ],
        "anim": {
            "kind": "tree",
            "title": "树 = [3, 9, 20, None, None, 15, 7]",
            "steps": [
                {
                    "line": 4,
                    "desc": "从根 3 向下递归，先探测左叶子 9：左右均为空，返回深度 1。",
                    "nodes": ["3", "9", "20", None, None, "15", "7"],
                    "highlight": [1],
                    "done": [1],
                    "auxTitle": "子树返回值",
                    "auxItems": ["depth(9)=1"],
                    "vars": {"node": 9, "d": 1},
                },
                {
                    "line": 5,
                    "desc": "进入右子树 20，探测叶子 15 和 7，各自返回深度 1。",
                    "nodes": ["3", "9", "20", None, None, "15", "7"],
                    "highlight": [5, 6],
                    "done": [1, 5, 6],
                    "auxTitle": "子树返回值",
                    "auxItems": ["depth(9)=1", "depth(15)=1", "depth(7)=1"],
                    "vars": {"node": 20},
                },
                {
                    "line": 6,
                    "desc": "节点 20 汇总：max(1, 1) + 1 = 2，向上返回给根 3。",
                    "nodes": ["3", "9", "20", None, None, "15", "7"],
                    "highlight": [2],
                    "done": [1, 2, 5, 6],
                    "auxTitle": "子树返回值",
                    "auxItems": ["depth(9)=1", "depth(20)=2"],
                    "vars": {"left_d": 1, "right_d": 2},
                },
                {
                    "line": 6,
                    "desc": "根节点 3 汇总：max(1, 2) + 1 = 3，整树最大深度为 3！",
                    "nodes": ["3", "9", "20", None, None, "15", "7"],
                    "highlight": [0],
                    "done": [0, 1, 2, 5, 6],
                    "auxTitle": "最终深度",
                    "auxItems": ["3"],
                    "vars": {"ans": 3},
                },
            ],
        },
    },
    "W04-226 翻转二叉树": {
        "lc": "LC 226",
        "title": "翻转二叉树",
        "difficulty": "简单",
        "pattern": "前序/后序 DFS 递归交换左右子",
        "intuition": "把一棵树左右镜像翻转，只要把当前节点的左右孩子指针互换，再递归对左右子树做完全相同的镜像翻转即可。",
        "complexity": {"time": "O(N)", "space": "O(H)"},
        "code": (
            "def invert_tree(root: TreeNode | None) -> TreeNode | None:\n"
            "    if not root:\n"
            "        return None\n"
            "    root.left, root.right = root.right, root.left\n"
            "    invert_tree(root.left)\n"
            "    invert_tree(root.right)\n"
            "    return root"
        ),
        "lineNotes": [
            {"line": 2, "text": "空节点无需翻转，直接返回 None"},
            {"line": 4, "text": "前序位置原地互换左右子树引用"},
            {"line": 5, "text": "递归翻转互换后的左右子树内部结构"},
            {"line": 7, "text": "返回当前子树根节点"},
        ],
        "pitfalls": [
            "若写成中序位置交换（先递归 left，再 swap，再递归 right），会把原先的左子树翻转两次而漏掉原先的右子树！",
            "Python 必须用并行赋值 root.left, root.right = root.right, root.left，避免先覆盖掉一侧引用。",
        ],
        "anim": {
            "kind": "tree",
            "title": "树 = [4, 2, 7, 1, 3, 6, 9]",
            "steps": [
                {
                    "line": 1,
                    "desc": "初始二叉树，准备从根 4 开始前序镜像翻转。",
                    "nodes": ["4", "2", "7", "1", "3", "6", "9"],
                    "highlight": [0],
                    "done": [],
                    "vars": {"node": 4},
                },
                {
                    "line": 4,
                    "desc": "交换根 4 的左右子树：2 子树与 7 子树整体互换！",
                    "nodes": ["4", "7", "2", "6", "9", "1", "3"],
                    "highlight": [1, 2],
                    "done": [0],
                    "vars": {"swap": "2 <-> 7"},
                },
                {
                    "line": 5,
                    "desc": "递归翻转左子 7：交换其孩子 6 与 9。",
                    "nodes": ["4", "7", "2", "9", "6", "1", "3"],
                    "highlight": [3, 4],
                    "done": [0, 1, 3, 4],
                    "vars": {"swap": "6 <-> 9"},
                },
                {
                    "line": 6,
                    "desc": "递归翻转右子 2：交换其孩子 1 与 3，全树翻转完成！",
                    "nodes": ["4", "7", "2", "9", "6", "3", "1"],
                    "highlight": [5, 6],
                    "done": [0, 1, 2, 3, 4, 5, 6],
                    "vars": {"swap": "1 <-> 3"},
                },
            ],
        },
    },
    "W04-101 对称二叉树": {
        "lc": "LC 101",
        "title": "对称二叉树",
        "difficulty": "简单",
        "pattern": "双指针镜像同步递归",
        "intuition": "一棵树是否轴对称，不能只看每个节点「左==右」，而要同步比较左右两棵子树：外侧对（a.left vs b.right）和内侧对（a.right vs b.left）必须完全镜像相等。",
        "complexity": {"time": "O(N)", "space": "O(H)"},
        "code": (
            "def is_symmetric(root: TreeNode | None) -> bool:\n"
            "    def mirror(a: TreeNode | None, b: TreeNode | None) -> bool:\n"
            "        if not a and not b:\n"
            "            return True\n"
            "        if not a or not b or a.val != b.val:\n"
            "            return False\n"
            "        return mirror(a.left, b.right) and mirror(a.right, b.left)\n"
            "    return mirror(root.left, root.right) if root else True"
        ),
        "lineNotes": [
            {"line": 3, "text": "两侧同时为空才对称返回 True"},
            {"line": 5, "text": "仅一侧为空或数值不等，立即短路返回 False"},
            {"line": 7, "text": "核心交叉配对：外侧配外侧（左对右），内侧配内侧（右对左）"},
            {"line": 8, "text": "从根节点的左右孩子成对启动检验"},
        ],
        "pitfalls": [
            "写成 mirror(a.left, b.left) and mirror(a.right, b.right) 会变成判断「两棵树相同」而不是「镜像对称」。",
            "试图用中序遍历序列是否回文来判断是错误的，典型反例是 [1, 2, 2, 2, None, 2] 结构不对称但中序回文。",
        ],
        "anim": {
            "kind": "tree",
            "title": "树 = [1, 2, 2, 3, 4, 4, 3]",
            "steps": [
                {
                    "line": 8,
                    "desc": "从根 1 出发，启动镜像配对 mirror(2, 2)。",
                    "nodes": ["1", "2", "2", "3", "4", "4", "3"],
                    "highlight": [1, 2],
                    "done": [0],
                    "auxTitle": "比对队列",
                    "auxItems": ["(2, 2) 相等"],
                    "vars": {"a": 2, "b": 2},
                },
                {
                    "line": 7,
                    "desc": "比对外侧对 mirror(a.left=3, b.right=3)，值相等且子均空 -> True。",
                    "nodes": ["1", "2", "2", "3", "4", "4", "3"],
                    "highlight": [3, 6],
                    "done": [0, 3, 6],
                    "auxTitle": "外侧配对",
                    "auxItems": ["(3, 3) -> True"],
                    "vars": {"outer": True},
                },
                {
                    "line": 7,
                    "desc": "比对内侧对 mirror(a.right=4, b.left=4)，值相等且子均空 -> True。",
                    "nodes": ["1", "2", "2", "3", "4", "4", "3"],
                    "highlight": [4, 5],
                    "done": [0, 3, 4, 5, 6],
                    "auxTitle": "内侧配对",
                    "auxItems": ["(4, 4) -> True"],
                    "vars": {"inner": True},
                },
                {
                    "line": 8,
                    "desc": "外侧与内侧全为 True，确认整棵二叉树轴对称！",
                    "nodes": ["1", "2", "2", "3", "4", "4", "3"],
                    "highlight": [0],
                    "done": [0, 1, 2, 3, 4, 5, 6],
                    "auxTitle": "结果",
                    "auxItems": ["True"],
                    "vars": {"ans": True},
                },
            ],
        },
    },
    "W04-543 二叉树直径": {
        "lc": "LC 543",
        "title": "二叉树的直径",
        "difficulty": "简单",
        "pattern": "后序 DFS：向上返深度，顺手更新拐点直径",
        "intuition": "任意一条最长路径必有一个最高拐点 node，路径边数等于「左子树深度 + 右子树深度」。因此在求深度的后序递归里顺手用 l + r 刷新全局最大值即可，一次遍历搞定。",
        "complexity": {"time": "O(N)", "space": "O(H)"},
        "code": (
            "def diameter_of_binary_tree(root: TreeNode | None) -> int:\n"
            "    best = 0\n"
            "    def depth(node: TreeNode | None) -> int:\n"
            "        nonlocal best\n"
            "        if not node:\n"
            "            return 0\n"
            "        l = depth(node.left)\n"
            "        r = depth(node.right)\n"
            "        best = max(best, l + r)\n"
            "        return max(l, r) + 1\n"
            "    depth(root)\n"
            "    return best"
        ),
        "lineNotes": [
            {"line": 4, "text": "nonlocal best 允许内层递归刷新全局最长边数"},
            {"line": 9, "text": "经过当前节点拐弯的最长路径边数正好是 l + r"},
            {"line": 10, "text": "向父节点只能贡献单侧最长链 max(l, r) + 1（路径不能分叉）"},
            {"line": 12, "text": "返回全局记录的最大直径 best"},
        ],
        "pitfalls": [
            "直径不一定经过根节点！如果只算 root 的左深+右深会错失躲在子树内部的最长路径。",
            "题目定义的直径是「边数」不是「节点数」，所以拐点处更新的是 l + r 而不是 l + r + 1。",
        ],
        "anim": {
            "kind": "tree",
            "title": "树 = [1, 2, 3, 4, 5]",
            "steps": [
                {
                    "line": 10,
                    "desc": "叶子 4、5 返回深度 1；各自拐点直径 0+0=0。",
                    "nodes": ["1", "2", "3", "4", "5", None, None],
                    "highlight": [3, 4],
                    "done": [3, 4],
                    "vars": {"d(4)": 1, "d(5)": 1, "best": 0},
                },
                {
                    "line": 9,
                    "desc": "回到节点 2：l=1, r=1，经过 2 的路径 4-2-5 边数=2，best->2；向上返深度 2。",
                    "nodes": ["1", "2", "3", "4", "5", None, None],
                    "highlight": [1, 3, 4],
                    "done": [1, 3, 4],
                    "auxTitle": "当前候选直径",
                    "auxItems": ["4-2-5 (边数=2)"],
                    "vars": {"d(2)": 2, "best": 2},
                },
                {
                    "line": 10,
                    "desc": "访问右子 3（叶子）：l=0, r=0，向上返深度 1。",
                    "nodes": ["1", "2", "3", "4", "5", None, None],
                    "highlight": [2],
                    "done": [1, 2, 3, 4],
                    "vars": {"d(3)": 1, "best": 2},
                },
                {
                    "line": 9,
                    "desc": "回到根 1：l=2, r=1，路径 4-2-1-3 边数=3，刷新 best = 3 并返回！",
                    "nodes": ["1", "2", "3", "4", "5", None, None],
                    "highlight": [0, 1, 2, 3],
                    "done": [0, 1, 2, 3, 4],
                    "auxTitle": "最长路径",
                    "auxItems": ["4-2-1-3 (边数=3)"],
                    "vars": {"best": 3},
                },
            ],
        },
    },
    "W04-102 层序遍历": {
        "lc": "LC 102",
        "title": "二叉树的层序遍历",
        "difficulty": "中等",
        "pattern": "BFS 队列按层定长快照",
        "intuition": "队列天然按离根距离由近到远弹出节点。每轮循环开始前先记下当前队列长度 size，这一轮就只弹出这 size 个节点，刚好把同一层完整打包进一个子列表。",
        "complexity": {"time": "O(N)", "space": "O(N)"},
        "code": (
            "from collections import deque\n"
            "\n"
            "def level_order(root: TreeNode | None) -> list[list[int]]:\n"
            "    if not root:\n"
            "        return []\n"
            "    res: list[list[int]] = []\n"
            "    q = deque([root])\n"
            "    while q:\n"
            "        level: list[int] = []\n"
            "        for _ in range(len(q)):\n"
            "            node = q.popleft()\n"
            "            level.append(node.val)\n"
            "            if node.left:\n"
            "                q.append(node.left)\n"
            "            if node.right:\n"
            "                q.append(node.right)\n"
            "        res.append(level)\n"
            "    return res"
        ),
        "lineNotes": [
            {"line": 4, "text": "特判空树，否则 deque([None]) 会导致空指针访问"},
            {"line": 10, "text": "核心技巧：range(len(q)) 在进入本层前锁定当前层节点数"},
            {"line": 11, "text": "用 deque.popleft() 保证 O(1) 出队，避免 list.pop(0) 的 O(N)"},
            {"line": 17, "text": "一整层收集完毕后打包追加到 res"},
        ],
        "pitfalls": [
            "空树未特判直接 q = deque([root]) 会导致 None.val 抛 AttributeError。",
            "用普通列表 list.pop(0) 代替 deque.popleft() 会让出队退化成 O(N)。",
        ],
        "anim": {
            "kind": "tree",
            "title": "树 = [3, 9, 20, None, None, 15, 7]",
            "steps": [
                {
                    "line": 7,
                    "desc": "根 3 入队，队列 q=[3]，准备扫描第 0 层（size=1）。",
                    "nodes": ["3", "9", "20", None, None, "15", "7"],
                    "highlight": [0],
                    "done": [],
                    "auxTitle": "队列 q",
                    "auxItems": ["3"],
                    "vars": {"level": 0, "size": 1},
                },
                {
                    "line": 17,
                    "desc": "弹出 3 收集 [3]，同时将左右孩子 9、20 入队。",
                    "nodes": ["3", "9", "20", None, None, "15", "7"],
                    "highlight": [1, 2],
                    "done": [0],
                    "auxTitle": "队列 q",
                    "auxItems": ["9", "20"],
                    "vars": {"res": "[[3]]"},
                },
                {
                    "line": 17,
                    "desc": "第 1 层 size=2：弹出 9、20 收集 [9, 20]，将 15、7 入队。",
                    "nodes": ["3", "9", "20", None, None, "15", "7"],
                    "highlight": [5, 6],
                    "done": [0, 1, 2],
                    "auxTitle": "队列 q",
                    "auxItems": ["15", "7"],
                    "vars": {"res": "[[3],[9,20]]"},
                },
                {
                    "line": 18,
                    "desc": "第 2 层弹出 15、7 收集 [15, 7]，队列空，返回三层结果！",
                    "nodes": ["3", "9", "20", None, None, "15", "7"],
                    "highlight": [],
                    "done": [0, 1, 2, 5, 6],
                    "auxTitle": "最终输出 res",
                    "auxItems": ["[3]", "[9, 20]", "[15, 7]"],
                    "vars": {"levels": 3},
                },
            ],
        },
    },
    "W04-108 有序数组转 BST": {
        "lc": "LC 108",
        "title": "将有序数组转换为二叉搜索树",
        "difficulty": "简单",
        "pattern": "中点建根 + 区间分治",
        "intuition": "有序数组就是 BST 的中序遍历结果。为了保证高度平衡（左右子树节点数差 <= 1），每次取区间正中间元素当根节点，左半段建左子树，右半段建右子树即可。",
        "complexity": {"time": "O(N)", "space": "O(log N)"},
        "code": (
            "def sorted_array_to_bst(nums: list[int]) -> TreeNode | None:\n"
            "    def build(l: int, r: int) -> TreeNode | None:\n"
            "        if l > r:\n"
            "            return None\n"
            "        mid = (l + r) // 2\n"
            "        node = TreeNode(nums[mid])\n"
            "        node.left = build(l, mid - 1)\n"
            "        node.right = build(mid + 1, r)\n"
            "        return node\n"
            "    return build(0, len(nums) - 1)"
        ),
        "lineNotes": [
            {"line": 2, "text": "传递下标闭区间 [l, r]，避免切片 nums[:mid] 带来额外 O(N) 拷贝"},
            {"line": 3, "text": "空区间 l > r 时返回 None 作为空叶子"},
            {"line": 5, "text": "取中点作根，让左右子树规模尽量均等从而严格平衡"},
            {"line": 7, "text": "左区间 [l, mid-1] 全小于根，右区间 [mid+1, r] 全大于根"},
        ],
        "pitfalls": [
            "直接传切片 nums[:mid] 和 nums[mid+1:] 会把空间和时间额外多拷贝 O(N log N)。",
            "闭区间 [l, r] 的空区间条件是 l > r；若写错成 l >= r 会漏建所有叶子节点。",
        ],
        "anim": {
            "kind": "tree",
            "title": "nums = [-10, -3, 0, 5, 9]",
            "steps": [
                {
                    "line": 6,
                    "desc": "区间 [0..4] 取中点 mid=2，以 nums[2]=0 建立整棵树的根。",
                    "nodes": ["0", None, None, None, None, None, None],
                    "highlight": [0],
                    "done": [0],
                    "auxTitle": "当前区间",
                    "auxItems": ["[-10, -3, (0), 5, 9]"],
                    "vars": {"l": 0, "r": 4, "mid": 2},
                },
                {
                    "line": 7,
                    "desc": "左半区 [0..1] 取 mid=0，建左子 -10；其右半区 [1..1] 建节点 -3。",
                    "nodes": ["0", "-10", None, None, "-3", None, None],
                    "highlight": [1, 4],
                    "done": [0, 1, 4],
                    "auxTitle": "左子区间",
                    "auxItems": ["[(-10), -3]"],
                    "vars": {"left_root": -10},
                },
                {
                    "line": 8,
                    "desc": "右半区 [3..4] 取 mid=3，建右子 5；其右半区 [4..4] 建节点 9。",
                    "nodes": ["0", "-10", "5", None, "-3", None, "9"],
                    "highlight": [2, 6],
                    "done": [0, 1, 2, 4, 6],
                    "auxTitle": "右子区间",
                    "auxItems": ["[(5), 9]"],
                    "vars": {"right_root": 5},
                },
                {
                    "line": 10,
                    "desc": "左右子树高度均为 2，构造出严格高度平衡的 BST！",
                    "nodes": ["0", "-10", "5", None, "-3", None, "9"],
                    "highlight": [0],
                    "done": [0, 1, 2, 4, 6],
                    "auxTitle": "平衡检验",
                    "auxItems": ["|hL - hR| = |2 - 2| = 0"],
                    "vars": {"balanced": True},
                },
            ],
        },
    },
    "W04-199 右视图": {
        "lc": "LC 199",
        "title": "二叉树的右视图",
        "difficulty": "中等",
        "pattern": "根-右-左优先 DFS（首次到达深度即收）",
        "intuition": "站在右侧看，每一层只能看见最右边的那个节点。DFS 时先走右子树再走左子树，每当第一次到达某个新深度（depth == len(res)），遇到的第一个节点必定是这一层最右侧的节点。",
        "complexity": {"time": "O(N)", "space": "O(H)"},
        "code": (
            "def right_side_view(root: TreeNode | None) -> list[int]:\n"
            "    res: list[int] = []\n"
            "    def dfs(node: TreeNode | None, depth: int) -> None:\n"
            "        if not node:\n"
            "            return\n"
            "        if depth == len(res):\n"
            "            res.append(node.val)\n"
            "        dfs(node.right, depth + 1)\n"
            "        dfs(node.left, depth + 1)\n"
            "    dfs(root, 0)\n"
            "    return res"
        ),
        "lineNotes": [
            {"line": 6, "text": "len(res) 恰好代表已经收集了多少层；相等说明是首次抵达该层"},
            {"line": 8, "text": "优先递归右子树，确保每层第一个到达的节点一定是最靠右的"},
            {"line": 9, "text": "仍必须递归左子树！防止右子树较浅、左子树更深露出底部节点"},
            {"line": 11, "text": "返回从顶到底的右侧可见节点序列"},
        ],
        "pitfalls": [
            "只一路沿着 root = root.right 走是错的！当左子树比右子树更深时，底层的左子树节点从右边也能看到。",
            "先递归 left 再递归 right 时若仍用 depth == len(res) 会变成左视图。",
        ],
        "anim": {
            "kind": "tree",
            "title": "树 = [1, 2, 3, None, 5, None, None]（左子树更深）",
            "steps": [
                {
                    "line": 7,
                    "desc": "depth=0 到达根 1，len(res)==0，收入 1！优先走右子 3。",
                    "nodes": ["1", "2", "3", None, "5", None, None],
                    "highlight": [0],
                    "done": [0],
                    "auxTitle": "右视图 res",
                    "auxItems": ["1"],
                    "vars": {"depth": 0},
                },
                {
                    "line": 7,
                    "desc": "depth=1 到达右子 3，len(res)==1，收入 3！3 无子节点回溯。",
                    "nodes": ["1", "2", "3", None, "5", None, None],
                    "highlight": [2],
                    "done": [0, 2],
                    "auxTitle": "右视图 res",
                    "auxItems": ["1", "3"],
                    "vars": {"depth": 1},
                },
                {
                    "line": 9,
                    "desc": "回溯到根 1 进入左子 2：depth=1 != len(res)=2，2 被 3 挡住不收录。",
                    "nodes": ["1", "2", "3", None, "5", None, None],
                    "highlight": [1],
                    "done": [0, 2],
                    "auxTitle": "右视图 res",
                    "auxItems": ["1", "3"],
                    "vars": {"depth": 1, "skip": 2},
                },
                {
                    "line": 7,
                    "desc": "继续探测 2.right(5)：depth=2 == len(res)=2，5 从右子树下方露出，收入 5！",
                    "nodes": ["1", "2", "3", None, "5", None, None],
                    "highlight": [4],
                    "done": [0, 2, 4],
                    "auxTitle": "右视图 res",
                    "auxItems": ["1", "3", "5"],
                    "vars": {"ans": "[1, 3, 5]"},
                },
            ],
        },
    },
    "W04-114 二叉树展开为链表": {
        "lc": "LC 114",
        "title": "二叉树展开为链表",
        "difficulty": "中等",
        "pattern": "原地找左子树最右前驱（Morris 思想 O(1) 空间）",
        "intuition": "前序遍历中，左子树全部走完后的最后一个节点（即左子树的最右节点）后面紧接着就是原右子树。把 cur.right 嫁接到左子树最右节点下，再把左子树整体移到 cur.right 并将 cur.left 置空即可。",
        "complexity": {"time": "O(N)", "space": "O(1)"},
        "code": (
            "def flatten(root: TreeNode | None) -> None:\n"
            "    cur = root\n"
            "    while cur:\n"
            "        if cur.left:\n"
            "            pre = cur.left\n"
            "            while pre.right:\n"
            "                pre = pre.right\n"
            "            pre.right = cur.right\n"
            "            cur.right = cur.left\n"
            "            cur.left = None\n"
            "        cur = cur.right"
        ),
        "lineNotes": [
            {"line": 4, "text": "只在 cur 有左子树时才需要搬移"},
            {"line": 6, "text": "一路向右找到左子树前序遍历的最后一个节点 pre"},
            {"line": 8, "text": "把原右子树整棵挂到 pre.right 上，保持前序顺序不变"},
            {"line": 10, "text": "把左子树翻到右边，并务必把 cur.left 清空为 None"},
        ],
        "pitfalls": [
            "忘记执行 cur.left = None，虽然 right 链是对的，但树里仍残留左指针导致判题失败。",
            "虽然每个节点可能被 pre 扫一次，但每条右向边只被遍历常数次，整体时间复杂度仍是 O(N) 而非 O(N²)。",
        ],
        "anim": {
            "kind": "tree",
            "title": "树 = [1, 2, 5, 3, 4, None, 6]",
            "steps": [
                {
                    "line": 7,
                    "desc": "cur=1 有左子 2，沿左子树一路找最右节点得 pre=4。",
                    "nodes": ["1", "2", "5", "3", "4", None, "6"],
                    "highlight": [0, 4],
                    "done": [],
                    "auxTitle": "嫁接目标",
                    "auxItems": ["pre=4", "右子树=5->6"],
                    "vars": {"cur": 1, "pre": 4},
                },
                {
                    "line": 10,
                    "desc": "令 4.right=5，再把左子树(2)搬到 1.right 且 1.left=None；1 就位！",
                    "nodes": ["1", None, "2", None, None, "3", "4"],
                    "highlight": [0, 2],
                    "done": [0],
                    "auxTitle": "当前右链",
                    "auxItems": ["1 -> 2 (4->5->6)"],
                    "vars": {"cur": 2},
                },
                {
                    "line": 10,
                    "desc": "cur=2 有左子 3(最右就是 3)：令 3.right=4，将 3 搬到 2.right，2.left=None。",
                    "nodes": ["1", None, "2", None, None, None, "3"],
                    "highlight": [2, 6],
                    "done": [0, 2],
                    "auxTitle": "当前右链",
                    "auxItems": ["1 -> 2 -> 3 -> 4 -> 5 -> 6"],
                    "vars": {"cur": 3},
                },
                {
                    "line": 11,
                    "desc": "剩余 3, 4, 5, 6 均无左子，cur 顺右链走完，原地展开完毕！",
                    "nodes": ["1", None, "2", None, None, None, "3"],
                    "highlight": [],
                    "done": [0, 2, 6],
                    "auxTitle": "最终单链表",
                    "auxItems": ["1->2->3->4->5->6"],
                    "vars": {"space": "O(1)"},
                },
            ],
        },
    },
    "W04-2 两数相加": {
        "lc": "LC 2",
        "title": "两数相加",
        "difficulty": "中等",
        "pattern": "哑节点 + 模拟竖式进位加法",
        "intuition": "链表恰好是按个位到高位逆序存储的，正好跟小学竖式从右往左相加完全一致！维护一个进位 carry，只要 l1、l2 或 carry 任意一个非零就继续生成下一位节点。",
        "complexity": {"time": "O(max(M,N))", "space": "O(1)"},
        "code": (
            "def add_two_numbers(l1: ListNode | None, l2: ListNode | None) -> ListNode | None:\n"
            "    dummy = tail = ListNode(0)\n"
            "    carry = 0\n"
            "    while l1 or l2 or carry:\n"
            "        v1 = l1.val if l1 else 0\n"
            "        v2 = l2.val if l2 else 0\n"
            "        carry, digit = divmod(v1 + v2 + carry, 10)\n"
            "        tail.next = ListNode(digit)\n"
            "        tail = tail.next\n"
            "        l1 = l1.next if l1 else None\n"
            "        l2 = l2.next if l2 else None\n"
            "    return dummy.next"
        ),
        "lineNotes": [
            {"line": 4, "text": "循环条件必须包含 or carry，统一处理最高位多出一个进位 1 的情况"},
            {"line": 5, "text": "两条链表长度不同时，较短的一方高位补 0"},
            {"line": 7, "text": "divmod 一次算出新进位 carry 和当前位数字 digit"},
            {"line": 12, "text": "返回哨兵节点的下一个节点作为结果表头"},
        ],
        "pitfalls": [
            "忘记处理最后的进位 carry（如 9->9 + 1 应得 0->0->1），写成 while l1 or l2 会丢掉最高位 1。",
            "一条链表提前走完后仍访问 l1.next 会抛 AttributeError，必须先判空。",
        ],
        "anim": {
            "kind": "linked_list",
            "title": "l1 = 2->4->3 (342), l2 = 5->6->4 (465)",
            "steps": [
                {
                    "line": 7,
                    "desc": "个位：2 + 5 + 0 = 7，写入节点 7，carry=0。",
                    "items": ["L1:2", "L1:4", "L1:3", "L2:5", "L2:6", "L2:4"],
                    "pointers": {"l1": 0, "l2": 3},
                    "highlight": [0, 3],
                    "done": [0, 3],
                    "auxTitle": "结果链表",
                    "auxItems": ["7"],
                    "vars": {"sum": 7, "carry": 0},
                },
                {
                    "line": 7,
                    "desc": "十位：4 + 6 + 0 = 10，写入节点 0，产生进位 carry=1！",
                    "items": ["L1:2", "L1:4", "L1:3", "L2:5", "L2:6", "L2:4"],
                    "pointers": {"l1": 1, "l2": 4},
                    "highlight": [1, 4],
                    "done": [0, 1, 3, 4],
                    "auxTitle": "结果链表",
                    "auxItems": ["7", "0"],
                    "vars": {"sum": 10, "carry": 1},
                },
                {
                    "line": 7,
                    "desc": "百位：3 + 4 + carry(1) = 8，写入节点 8，carry=0。",
                    "items": ["L1:2", "L1:4", "L1:3", "L2:5", "L2:6", "L2:4"],
                    "pointers": {"l1": 2, "l2": 5},
                    "highlight": [2, 5],
                    "done": [0, 1, 2, 3, 4, 5],
                    "auxTitle": "结果链表",
                    "auxItems": ["7", "0", "8"],
                    "vars": {"sum": 8, "carry": 0},
                },
                {
                    "line": 12,
                    "desc": "l1, l2 均空且 carry=0，返回 7->0->8（即 342+465=807）！",
                    "items": ["7", "0", "8"],
                    "pointers": {"head": 0},
                    "highlight": [0, 1, 2],
                    "done": [0, 1, 2],
                    "auxTitle": "验算",
                    "auxItems": ["342 + 465 = 807"],
                    "vars": {"ans": "7->0->8"},
                },
            ],
        },
    },
    # =========================================================================
    # W05: 二叉树进阶 + 二分查找全家桶 (10 problems)
    # =========================================================================
    "W05-98 验证 BST": {
        "lc": "LC 98",
        "title": "验证二叉搜索树",
        "difficulty": "中等",
        "pattern": "上下界区间约束 DFS",
        "intuition": "合法的 BST 不是只要求「左子 < 根 < 右子」，而是要求左子树的所有节点都严格小于根、右子树的所有节点都严格大于根！向下递归时把合法开区间 (lo, hi) 不断收紧并传递下去即可。",
        "complexity": {"time": "O(N)", "space": "O(H)"},
        "code": (
            "def is_valid_bst(root: TreeNode | None) -> bool:\n"
            "    def dfs(node: TreeNode | None, lo: float, hi: float) -> bool:\n"
            "        if not node:\n"
            "            return True\n"
            "        if not (lo < node.val < hi):\n"
            "            return False\n"
            "        return (\n"
            "            dfs(node.left, lo, node.val)\n"
            "            and dfs(node.right, node.val, hi)\n"
            "        )\n"
            "    return dfs(root, float('-inf'), float('inf'))"
        ),
        "lineNotes": [
            {"line": 5, "text": "必须严格不等式 lo < val < hi，BST 不允许相等节点"},
            {"line": 8, "text": "进入左子树，上界收紧为当前节点值 node.val"},
            {"line": 9, "text": "进入右子树，下界收紧为当前节点值 node.val"},
            {"line": 11, "text": "用正负无穷初始化，兼容节点值取到 32 位整型边界的场景"},
        ],
        "pitfalls": [
            "只检查 node.left.val < node.val < node.right.val 会误放过 [5, 1, 6, None, None, 3, 7]（右子树里的 3 小于根 5）。",
            "把初始上下界写死成 -2^31 和 2^31-1，遇到节点值正好等于 INT_MIN/INT_MAX 会误判 False。",
        ],
        "anim": {
            "kind": "tree",
            "title": "反例检验：树 = [5, 1, 6, None, None, 3, 7]",
            "steps": [
                {
                    "line": 5,
                    "desc": "检查根 5 ∈ (-∞, +∞) 合法；进入左子 1，区间收紧为 (-∞, 5)。",
                    "nodes": ["5", "1", "6", None, None, "3", "7"],
                    "highlight": [0, 1],
                    "done": [0, 1],
                    "auxTitle": "当前区间 (lo, hi)",
                    "auxItems": ["1 ∈ (-∞, 5) ✓"],
                    "vars": {"node": 1, "ok": True},
                },
                {
                    "line": 9,
                    "desc": "进入右子 6，下界收紧为 (5, +∞)；6 ∈ (5, +∞) 合法。",
                    "nodes": ["5", "1", "6", None, None, "3", "7"],
                    "highlight": [2],
                    "done": [0, 1, 2],
                    "auxTitle": "当前区间 (lo, hi)",
                    "auxItems": ["6 ∈ (5, +∞) ✓"],
                    "vars": {"node": 6, "ok": True},
                },
                {
                    "line": 8,
                    "desc": "进入 6 的左子 3，区间收紧为 (5, 6)：3 不满足 5 < 3 < 6，立刻报错！",
                    "nodes": ["5", "1", "6", None, None, "3", "7"],
                    "highlight": [5],
                    "done": [0, 1, 2],
                    "auxTitle": "越界告警",
                    "auxItems": ["3 ∉ (5, 6) ✗"],
                    "vars": {"node": 3, "ok": False},
                },
                {
                    "line": 6,
                    "desc": "短路向上返回 False，成功抓出藏在右子树里的违规节点 3！",
                    "nodes": ["5", "1", "6", None, None, "3", "7"],
                    "highlight": [0, 5],
                    "done": [],
                    "auxTitle": "校验结果",
                    "auxItems": ["False"],
                    "vars": {"ans": False},
                },
            ],
        },
    },
    "W05-230 BST 第 K 小": {
        "lc": "LC 230",
        "title": "二叉搜索树中第 K 小的元素",
        "difficulty": "中等",
        "pattern": "迭代中序遍历 + 第 K 步提前剪枝",
        "intuition": "BST 的中序遍历天生是从小到大的严格递增序列。用迭代栈模拟中序遍历，每弹出一个节点就把 k 减 1，当 k 降到 0 时直接返回答案，连整棵树都不用走完！",
        "complexity": {"time": "O(H+K)", "space": "O(H)"},
        "code": (
            "def kth_smallest(root: TreeNode | None, k: int) -> int:\n"
            "    stack: list[TreeNode] = []\n"
            "    cur = root\n"
            "    while cur or stack:\n"
            "        while cur:\n"
            "            stack.append(cur)\n"
            "            cur = cur.left\n"
            "        cur = stack.pop()\n"
            "        k -= 1\n"
            "        if k == 0:\n"
            "            return cur.val\n"
            "        cur = cur.right\n"
            "    return -1"
        ),
        "lineNotes": [
            {"line": 6, "text": "一路向左压栈，栈顶始终是当前未访问的最小元素"},
            {"line": 8, "text": "每次 pop 恰好按从小到大顺序产出下一个元素"},
            {"line": 10, "text": "命中第 k 个立即 return，提前结束无需遍历右半棵树"},
            {"line": 12, "text": "未到第 k 个时转向右子树继续找比它略大的数"},
        ],
        "pitfalls": [
            "把整棵树递归中序收集进数组再取 res[k-1] 虽然能过，但时间和空间都是 O(N)，无法提前终止。",
            "面试进阶追问「如果 BST 频繁插入删除且频繁查第 K 小怎么办」——在每个节点维护子树大小 size 字段，就能 O(H) 二分定位。",
        ],
        "anim": {
            "kind": "tree",
            "title": "BST = [5, 3, 6, 2, 4], k = 3",
            "steps": [
                {
                    "line": 6,
                    "desc": "从根 5 一路向左压栈：[5, 3, 2]，栈顶 2 是全树最小值。",
                    "nodes": ["5", "3", "6", "2", "4", None, None],
                    "highlight": [0, 1, 3],
                    "done": [],
                    "auxTitle": "栈 stack",
                    "auxItems": ["5", "3", "2"],
                    "vars": {"k": 3},
                },
                {
                    "line": 9,
                    "desc": "第 1 次弹出 2，k 减为 2；2 无右子。",
                    "nodes": ["5", "3", "6", "2", "4", None, None],
                    "highlight": [3],
                    "done": [3],
                    "auxTitle": "栈 stack",
                    "auxItems": ["5", "3"],
                    "vars": {"pop": 2, "k": 2},
                },
                {
                    "line": 12,
                    "desc": "第 2 次弹出 3，k 减为 1；转向 3.right(4) 并将其压栈。",
                    "nodes": ["5", "3", "6", "2", "4", None, None],
                    "highlight": [1, 4],
                    "done": [3, 1],
                    "auxTitle": "栈 stack",
                    "auxItems": ["5", "4"],
                    "vars": {"pop": 3, "k": 1},
                },
                {
                    "line": 11,
                    "desc": "第 3 次弹出 4，k 降为 0！直接返回 4（根本无需访问 5 和 6）！",
                    "nodes": ["5", "3", "6", "2", "4", None, None],
                    "highlight": [4],
                    "done": [3, 1, 4],
                    "auxTitle": "提前返回",
                    "auxItems": ["第3小 = 4"],
                    "vars": {"k": 0, "ans": 4},
                },
            ],
        },
    },
    "W05-105 前中序构造树": {
        "lc": "LC 105",
        "title": "从前序与中序遍历序列构造二叉树",
        "difficulty": "中等",
        "pattern": "哈希定位中序根 + 区间下标分治",
        "intuition": "前序序列的第一个元素一定是当前子树的根；用哈希表 O(1) 查到这个根在中序序列的位置，就能立刻算出左子树有多少个节点 left_size，从而把前序和中序都精准切成左、右两半递归建树。",
        "complexity": {"time": "O(N)", "space": "O(N)"},
        "code": (
            "def build_tree(preorder: list[int], inorder: list[int]) -> TreeNode | None:\n"
            "    idx = {v: i for i, v in enumerate(inorder)}\n"
            "    def build(pl: int, pr: int, il: int, ir: int) -> TreeNode | None:\n"
            "        if pl > pr:\n"
            "            return None\n"
            "        root_val = preorder[pl]\n"
            "        root = TreeNode(root_val)\n"
            "        mid = idx[root_val]\n"
            "        left_size = mid - il\n"
            "        root.left = build(pl + 1, pl + left_size, il, mid - 1)\n"
            "        root.right = build(pl + left_size + 1, pr, mid + 1, ir)\n"
            "        return root\n"
            "    n = len(preorder)\n"
            "    return build(0, n - 1, 0, n - 1)"
        ),
        "lineNotes": [
            {"line": 2, "text": "预建中序「值 -> 下标」哈希表，把每次找根位置从 O(N) 降到 O(1)"},
            {"line": 6, "text": "前序区间首元素 preorder[pl] 就是当前子树根节点"},
            {"line": 9, "text": "中序里根左侧长度 mid - il 就是左子树节点总数 left_size"},
            {"line": 10, "text": "利用 left_size 把前序区间精准切分为 [pl+1..pl+left_size] 和剩余右段"},
        ],
        "pitfalls": [
            "在递归里调用 inorder.index(root_val) 且直接做列表切片，会让时间退化到 O(N²)。",
            "前序右边界易错写成 pl + mid 而不是 pl + left_size（当进入右子树时 il != 0，mid 不是左子树节点数！）。",
        ],
        "anim": {
            "kind": "tree",
            "title": "pre = [3, 9, 20, 15, 7], in = [9, 3, 15, 20, 7]",
            "steps": [
                {
                    "line": 7,
                    "desc": "前序首位 3 为根，查中序 idx[3]=1，得左子树大小 left_size = 1 - 0 = 1。",
                    "nodes": ["3", None, None, None, None, None, None],
                    "highlight": [0],
                    "done": [0],
                    "auxTitle": "区间切分",
                    "auxItems": ["左in:[9]", "根:3", "右in:[15,20,7]"],
                    "vars": {"root": 3, "left_size": 1},
                },
                {
                    "line": 10,
                    "desc": "构建左子树 pre=[9], in=[9]：建立节点 9，其左右均为空返回。",
                    "nodes": ["3", "9", None, None, None, None, None],
                    "highlight": [1],
                    "done": [0, 1],
                    "auxTitle": "左子树完成",
                    "auxItems": ["left = Node(9)"],
                    "vars": {"pl": 1, "pr": 1},
                },
                {
                    "line": 11,
                    "desc": "构建右子树 pre=[20, 15, 7], in=[15, 20, 7]：首位 20 为根，left_size=1。",
                    "nodes": ["3", "9", "20", None, None, None, None],
                    "highlight": [2],
                    "done": [0, 1, 2],
                    "auxTitle": "右子树切分",
                    "auxItems": ["左:[15]", "根:20", "右:[7]"],
                    "vars": {"root": 20, "left_size": 1},
                },
                {
                    "line": 12,
                    "desc": "依次建立 20 的左子 15 与右子 7，整棵二叉树完美还原！",
                    "nodes": ["3", "9", "20", None, None, "15", "7"],
                    "highlight": [5, 6],
                    "done": [0, 1, 2, 5, 6],
                    "auxTitle": "建树完成",
                    "auxItems": ["[3, 9, 20, null, null, 15, 7]"],
                    "vars": {"nodes": 5},
                },
            ],
        },
    },
    "W05-437 路径总和 III": {
        "lc": "LC 437",
        "title": "路径总和 III",
        "difficulty": "中等",
        "pattern": "树上前缀和 + 哈希表回溯撤销",
        "intuition": "把 LC 560「和为 K 的子数组」搬到二叉树上！DFS 从根到当前节点形成一条一维数组，用哈希表记录这条根到当前路径上的前缀和频次，查 cnt[cur - target] 即得当前结尾的合法路径数，离开节点时务必回溯减 1。",
        "complexity": {"time": "O(N)", "space": "O(N)"},
        "code": (
            "from collections import defaultdict\n"
            "\n"
            "def path_sum(root: TreeNode | None, target: int) -> int:\n"
            "    cnt: dict[int, int] = defaultdict(int)\n"
            "    cnt[0] = 1\n"
            "    def dfs(node: TreeNode | None, cur: int) -> int:\n"
            "        if not node:\n"
            "            return 0\n"
            "        cur += node.val\n"
            "        ans = cnt[cur - target]\n"
            "        cnt[cur] += 1\n"
            "        ans += dfs(node.left, cur) + dfs(node.right, cur)\n"
            "        cnt[cur] -= 1\n"
            "        return ans\n"
            "    return dfs(root, 0)"
        ),
        "lineNotes": [
            {"line": 5, "text": "cnt[0]=1 处理路径恰好从根节点开始的情形"},
            {"line": 10, "text": "先查 cur - target 命中次数，再登记当前前缀和 cur"},
            {"line": 12, "text": "带着当前路径的前缀和表深入左右子树"},
            {"line": 13, "text": "核心回溯：离开当前分支前把 cnt[cur] 减 1，防止污染兄弟子树！"},
        ],
        "pitfalls": [
            "忘记在递归返回前写 cnt[cur] -= 1，左子树的前缀和会串味到右子树，把根本不在同一条父子链上的路径误算进来。",
            "先 cnt[cur] += 1 再查 cnt[cur - target] 会在 target == 0 时把空路径算进去。",
        ],
        "anim": {
            "kind": "tree",
            "title": "树 = [10, 5, -3, 3, 2, None, 11], target = 8",
            "steps": [
                {
                    "line": 11,
                    "desc": "访问 10(cur=10) -> 5(cur=15)，查 15-8=7 无命中；cnt={0:1, 10:1, 15:1}。",
                    "nodes": ["10", "5", "-3", "3", "2", None, "11"],
                    "highlight": [0, 1],
                    "done": [],
                    "auxTitle": "路径前缀和 cnt",
                    "auxItems": ["0:1", "10:1", "15:1"],
                    "vars": {"cur": 15, "ans": 0},
                },
                {
                    "line": 10,
                    "desc": "到节点 3(cur=18)：查 18-8=10 命中 cnt[10]=1！找到路径 5->3，ans=1。",
                    "nodes": ["10", "5", "-3", "3", "2", None, "11"],
                    "highlight": [1, 3],
                    "done": [3],
                    "auxTitle": "路径前缀和 cnt",
                    "auxItems": ["0:1", "10:1", "15:1", "18:1"],
                    "vars": {"need": 10, "ans": 1},
                },
                {
                    "line": 13,
                    "desc": "回溯撤销 18，走 5->2(cur=17 无命中)，再回溯撤销 17、15，回到根 10！",
                    "nodes": ["10", "5", "-3", "3", "2", None, "11"],
                    "highlight": [0],
                    "done": [1, 3, 4],
                    "auxTitle": "回溯后 cnt",
                    "auxItems": ["0:1", "10:1"],
                    "vars": {"cur": 10, "ans": 1},
                },
                {
                    "line": 10,
                    "desc": "走右支 -3(cur=7) -> 11(cur=18)：查 18-8=10 命中！找到 -3->11，总 ans=2！",
                    "nodes": ["10", "5", "-3", "3", "2", None, "11"],
                    "highlight": [2, 6],
                    "done": [0, 1, 2, 3, 4, 6],
                    "auxTitle": "命中路径",
                    "auxItems": ["5->3", "-3->11"],
                    "vars": {"ans": 2},
                },
            ],
        },
    },
    "W05-236 最近公共祖先（高频！）": {
        "lc": "LC 236",
        "title": "二叉树的最近公共祖先",
        "difficulty": "中等",
        "pattern": "后序 DFS 向上汇报命中节点",
        "intuition": "把函数定义为「在当前子树里寻找 p 或 q，找到了谁就向上回报谁」。如果某节点的左右子树各回报了一个非空结果，说明 p 和 q 分居两侧，当前节点就是最近公共祖先；若只有一侧非空，把那一侧的汇报原样往上传递。",
        "complexity": {"time": "O(N)", "space": "O(H)"},
        "code": (
            "def lowest_common_ancestor(root: TreeNode | None, p: TreeNode, q: TreeNode) -> TreeNode | None:\n"
            "    if not root or root is p or root is q:\n"
            "        return root\n"
            "    left = lowest_common_ancestor(root.left, p, q)\n"
            "    right = lowest_common_ancestor(root.right, p, q)\n"
            "    if left and right:\n"
            "        return root\n"
            "    return left or right"
        ),
        "lineNotes": [
            {"line": 2, "text": "触底返回 None，或者一旦撞见 p/q 直接向上汇报（同时处理了 p 是 q 祖先的情形）"},
            {"line": 4, "text": "后序探查左右子树各自有没有发现 p 或 q"},
            {"line": 6, "text": "左右双双非空：p 和 q 首次在当前节点汇合，root 即为 LCA"},
            {"line": 8, "text": "仅单侧找到（或都没找到），原样透传给上层父节点"},
        ],
        "pitfalls": [
            "面试常追问「如果 p 就是 q 的祖先，直接 return root 没继续往下找 q 不会错吗？」——不会，题目保证 p、q 都在树中，此时 p 本身就是 LCA，继续往下找也是返回 p。",
            "若题目改成「p 或 q 可能不在树中」（LC 1644），则不能提前 return，必须完整后序遍历并用计数器确认两者都存在。",
        ],
        "anim": {
            "kind": "tree",
            "title": "树 = [3, 5, 1, 6, 2, 0, 8], p = 6, q = 2",
            "steps": [
                {
                    "line": 3,
                    "desc": "递归探左支 5->6：命中 p=6，直接向上返回 Node(6)！",
                    "nodes": ["3", "5", "1", "6", "2", "0", "8"],
                    "highlight": [3],
                    "done": [3],
                    "auxTitle": "子树汇报",
                    "auxItems": ["left(5) = 6"],
                    "vars": {"hit": "p=6"},
                },
                {
                    "line": 3,
                    "desc": "递归探右支 5->2：命中 q=2，直接向上返回 Node(2)！",
                    "nodes": ["3", "5", "1", "6", "2", "0", "8"],
                    "highlight": [4],
                    "done": [3, 4],
                    "auxTitle": "子树汇报",
                    "auxItems": ["left(5) = 6", "right(5) = 2"],
                    "vars": {"hit": "q=2"},
                },
                {
                    "line": 7,
                    "desc": "回到节点 5：left=6 且 right=2 双双非空！5 成为 LCA 并向上回报。",
                    "nodes": ["3", "5", "1", "6", "2", "0", "8"],
                    "highlight": [1],
                    "done": [1, 3, 4],
                    "auxTitle": "汇合点",
                    "auxItems": ["Node(5) = LCA"],
                    "vars": {"left": 6, "right": 2},
                },
                {
                    "line": 8,
                    "desc": "根 3 的右子树(1,0,8)均返回 None，根 3 执行 left or right 透传返回 Node(5)！",
                    "nodes": ["3", "5", "1", "6", "2", "0", "8"],
                    "highlight": [0, 1],
                    "done": [0, 1, 2, 3, 4, 5, 6],
                    "auxTitle": "最终答案",
                    "auxItems": ["LCA(6, 2) = 5"],
                    "vars": {"ans": 5},
                },
            ],
        },
    },
    "W05-35 搜索插入位置": {
        "lc": "LC 35",
        "title": "搜索插入位置",
        "difficulty": "简单",
        "pattern": "标准二分找第一个 >= target（lower_bound）",
        "intuition": "无论 target 存不存在，要找的位置都是「第一个大于等于 target 的元素下标」。坚持闭区间不变量：l 左边严格 < target，r 右边 >= target，循环结束时 l 就是精确答案。",
        "complexity": {"time": "O(log N)", "space": "O(1)"},
        "code": (
            "def search_insert(nums: list[int], target: int) -> int:\n"
            "    l, r = 0, len(nums) - 1\n"
            "    while l <= r:\n"
            "        mid = l + (r - l) // 2\n"
            "        if nums[mid] < target:\n"
            "            l = mid + 1\n"
            "        else:\n"
            "            r = mid - 1\n"
            "    return l"
        ),
        "lineNotes": [
            {"line": 2, "text": "闭区间 [l, r]，初始覆盖全数组"},
            {"line": 5, "text": "nums[mid] < target 时，[l..mid] 全不合格，答案必在右侧"},
            {"line": 8, "text": "nums[mid] >= target 时，答案可能是 mid 或更左，先收缩 r"},
            {"line": 9, "text": "退出时 r+1 == l，l 正好指向首个 >= target 的位置（或末尾 n）"},
        ],
        "pitfalls": [
            "写成 return r 而不是 return l，在 target 比所有元素都小时会返回 -1。",
            "死记硬背多种开闭区间模板极易差一出错，全篇二分统一用「闭区间找第一个 >= target」最稳。",
        ],
        "anim": {
            "kind": "array_ptr",
            "title": "nums = [1, 3, 5, 6], target = 2",
            "steps": [
                {
                    "line": 4,
                    "desc": "l=0, r=3, mid=1：nums[1]=3 >= 2，收缩右边界 r = mid - 1 = 0。",
                    "items": ["1", "3", "5", "6"],
                    "pointers": {"l": 0, "mid": 1, "r": 3},
                    "highlight": [1],
                    "done": [],
                    "vars": {"l": 0, "r": 3, "mid": 1},
                },
                {
                    "line": 6,
                    "desc": "l=0, r=0, mid=0：nums[0]=1 < 2，推进左边界 l = mid + 1 = 1。",
                    "items": ["1", "3", "5", "6"],
                    "pointers": {"l": 0, "mid": 0, "r": 0},
                    "highlight": [0],
                    "done": [],
                    "vars": {"l": 0, "r": 0, "mid": 0},
                },
                {
                    "line": 3,
                    "desc": "此时 l=1 > r=0 退出循环，l 左边 [1] 全 < 2，l 处 3 >= 2！",
                    "items": ["1", "3", "5", "6"],
                    "pointers": {"r": 0, "l": 1},
                    "highlight": [1],
                    "done": [1],
                    "vars": {"l": 1, "r": 0},
                },
                {
                    "line": 9,
                    "desc": "直接返回 l = 1，正是 2 应该插入的有序下标！",
                    "items": ["1", "2*", "3", "5", "6"],
                    "pointers": {"insert": 1},
                    "highlight": [1],
                    "done": [1],
                    "auxTitle": "插入位置",
                    "auxItems": ["index = 1"],
                    "vars": {"ans": 1},
                },
            ],
        },
    },
    "W05-74 搜索二维矩阵": {
        "lc": "LC 74",
        "title": "搜索二维矩阵",
        "difficulty": "中等",
        "pattern": "二维坐标拉直 + 一次二分查找",
        "intuition": "每行递增且下一行首元素大于上一行尾元素，意味着把整个矩阵按行拼成一条长度 m*n 的一维数组是全局严格有序的！通过 divmod(mid, n) O(1) 映射回 (row, col) 做一次标准二分即可。",
        "complexity": {"time": "O(log(M·N))", "space": "O(1)"},
        "code": (
            "def search_matrix(matrix: list[list[int]], target: int) -> bool:\n"
            "    m, n = len(matrix), len(matrix[0])\n"
            "    l, r = 0, m * n - 1\n"
            "    while l <= r:\n"
            "        mid = l + (r - l) // 2\n"
            "        row, col = divmod(mid, n)\n"
            "        val = matrix[row][col]\n"
            "        if val == target:\n"
            "            return True\n"
            "        elif val < target:\n"
            "            l = mid + 1\n"
            "        else:\n"
            "            r = mid - 1\n"
            "    return False"
        ),
        "lineNotes": [
            {"line": 3, "text": "逻辑拉直为 [0, m*n - 1]，无需真正拷贝构造一维数组"},
            {"line": 6, "text": "核心坐标映射：行号=mid // 列数 n，列号=mid % 列数 n"},
            {"line": 8, "text": "直接按标准一维二分比较 val 与 target"},
            {"line": 14, "text": "区间耗尽仍未命中则返回 False"},
        ],
        "pitfalls": [
            "坐标映射误写成 divmod(mid, m)（除以行数 m 而不是列数 n），在非方阵下直接越界或算错元素！",
            "注意区分 LC 74（全局有序，O(log(MN)) 一次二分）和 LC 240（仅行列各自有序，需右上角 Z 字搜索 O(M+N)）。",
        ],
        "anim": {
            "kind": "array_ptr",
            "title": "2×4 矩阵拉直 = [1, 3, 5, 7 | 10, 11, 16, 20], target = 11",
            "steps": [
                {
                    "line": 6,
                    "desc": "l=0, r=7, mid=3 -> divmod(3, 4)=(0, 3) 值=7 < 11，l 移至 4。",
                    "items": ["1", "3", "5", "7", "10", "11", "16", "20"],
                    "pointers": {"l": 0, "mid": 3, "r": 7},
                    "highlight": [3],
                    "done": [],
                    "auxTitle": "坐标映射",
                    "auxItems": ["mid=3 -> (0,3)=7"],
                    "vars": {"l": 0, "r": 7, "val": 7},
                },
                {
                    "line": 6,
                    "desc": "l=4, r=7, mid=5 -> divmod(5, 4)=(1, 1) 值=11！",
                    "items": ["1", "3", "5", "7", "10", "11", "16", "20"],
                    "pointers": {"l": 4, "mid": 5, "r": 7},
                    "highlight": [5],
                    "done": [5],
                    "auxTitle": "坐标映射",
                    "auxItems": ["mid=5 -> (1,1)=11"],
                    "vars": {"l": 4, "r": 7, "val": 11},
                },
                {
                    "line": 9,
                    "desc": "val == target(11) 精准命中！只需 2 次比较。",
                    "items": ["1", "3", "5", "7", "10", "11", "16", "20"],
                    "pointers": {"mid": 5},
                    "highlight": [5],
                    "done": [5],
                    "auxTitle": "命中位置",
                    "auxItems": ["matrix[1][1] = 11"],
                    "vars": {"match": True},
                },
                {
                    "line": 9,
                    "desc": "直接返回 True，复杂度严格 O(log(M·N))。",
                    "items": ["1", "3", "5", "7", "10", "11", "16", "20"],
                    "pointers": {"hit": 5},
                    "highlight": [],
                    "done": [5],
                    "auxTitle": "返回值",
                    "auxItems": ["True"],
                    "vars": {"ans": True},
                },
            ],
        },
    },
    "W05-34 查找首尾位置": {
        "lc": "LC 34",
        "title": "在排序数组中查找元素的第一个和最后一个位置",
        "difficulty": "中等",
        "pattern": "复用一次 lower_bound 模板求左右边界",
        "intuition": "没必要手写两套容易搞混的二分！只写一个 lower_bound(x)（找首个 >= x 的位置）：target 的起始位置是 lower_bound(target)，结束位置就是 lower_bound(target + 1) - 1！",
        "complexity": {"time": "O(log N)", "space": "O(1)"},
        "code": (
            "def search_range(nums: list[int], target: int) -> list[int]:\n"
            "    def lower_bound(x: int) -> int:\n"
            "        l, r = 0, len(nums) - 1\n"
            "        while l <= r:\n"
            "            mid = l + (r - l) // 2\n"
            "            if nums[mid] < x:\n"
            "                l = mid + 1\n"
            "            else:\n"
            "                r = mid - 1\n"
            "        return l\n"
            "    start = lower_bound(target)\n"
            "    if start == len(nums) or nums[start] != target:\n"
            "        return [-1, -1]\n"
            "    end = lower_bound(target + 1) - 1\n"
            "    return [start, end]"
        ),
        "lineNotes": [
            {"line": 2, "text": "唯一核心子函数：返回首个 >= x 的下标"},
            {"line": 11, "text": "找 target 第一次出现的位置 start"},
            {"line": 12, "text": "越界或该位置不等于 target，说明数组中不存在 target"},
            {"line": 14, "text": "技巧：第一个 >= target+1 的位置减 1，必是最后一个 target！"},
        ],
        "pitfalls": [
            "未检查 start == len(nums) 就直接访问 nums[start]，当数组为空或 target 大于最大值时会越界。",
            "找到 target 后向左右线性扩展虽然看起来简单，但全数组都是 target 时会退化回 O(N)，不符合 O(log N) 要求。",
        ],
        "anim": {
            "kind": "array_ptr",
            "title": "nums = [5, 7, 7, 8, 8, 10], target = 8",
            "steps": [
                {
                    "line": 11,
                    "desc": "第 1 次二分 lower_bound(8)：l=0, r=5, mid=2(7<8) -> l=3。",
                    "items": ["5", "7", "7", "8", "8", "10"],
                    "pointers": {"l": 3, "r": 5},
                    "highlight": [2],
                    "done": [],
                    "vars": {"query": "lb(8)"},
                },
                {
                    "line": 11,
                    "desc": "mid=4(8>=8)->r=3；mid=3(8>=8)->r=2；退出得 start = 3（nums[3]==8 命中）！",
                    "items": ["5", "7", "7", "8", "8", "10"],
                    "pointers": {"start": 3},
                    "highlight": [3],
                    "done": [3],
                    "auxTitle": "边界进度",
                    "auxItems": ["start = 3"],
                    "vars": {"start": 3},
                },
                {
                    "line": 14,
                    "desc": "第 2 次二分 lower_bound(9)：定位到首个 >= 9 的下标 5(值 10)。",
                    "items": ["5", "7", "7", "8", "8", "10"],
                    "pointers": {"start": 3, "lb9": 5},
                    "highlight": [5],
                    "done": [3],
                    "auxTitle": "边界进度",
                    "auxItems": ["start = 3", "lb(9) = 5"],
                    "vars": {"lb9": 5},
                },
                {
                    "line": 15,
                    "desc": "end = lb(9) - 1 = 4，返回精准区间 [3, 4]！",
                    "items": ["5", "7", "7", "8", "8", "10"],
                    "pointers": {"start": 3, "end": 4},
                    "highlight": [3, 4],
                    "done": [3, 4],
                    "auxTitle": "最终结果",
                    "auxItems": ["[3, 4]"],
                    "vars": {"ans": "[3, 4]"},
                },
            ],
        },
    },
    "W05-33 搜索旋转排序数组": {
        "lc": "LC 33",
        "title": "搜索旋转排序数组",
        "difficulty": "中等",
        "pattern": "二分：每次必有一半完全有序，据此丢弃半边",
        "intuition": "把旋转数组从 mid 一刀切开，左半 [l..mid] 和右半 [mid..r] 之中必然至少有一半是严格递增有序的！先判断哪一半有序，再看 target 落不落在这个有序区间里，就能安全扔掉另一半。",
        "complexity": {"time": "O(log N)", "space": "O(1)"},
        "code": (
            "def search(nums: list[int], target: int) -> int:\n"
            "    l, r = 0, len(nums) - 1\n"
            "    while l <= r:\n"
            "        mid = l + (r - l) // 2\n"
            "        if nums[mid] == target:\n"
            "            return mid\n"
            "        if nums[l] <= nums[mid]:\n"
            "            if nums[l] <= target < nums[mid]:\n"
            "                r = mid - 1\n"
            "            else:\n"
            "                l = mid + 1\n"
            "        else:\n"
            "            if nums[mid] < target <= nums[r]:\n"
            "                l = mid + 1\n"
            "            else:\n"
            "                r = mid - 1\n"
            "    return -1"
        ),
        "lineNotes": [
            {"line": 7, "text": "必须带等号 <=！当只剩两个元素时 l == mid，左半边单元素是有序的"},
            {"line": 8, "text": "左半 [l..mid] 有序：若 target 落在此区间则搜左边，否则去右边"},
            {"line": 13, "text": "右半 [mid..r] 有序：若 target 落在此区间则搜右边，否则去左边"},
            {"line": 17, "text": "未找到返回 -1"},
        ],
        "pitfalls": [
            "第 7 行漏写等号写成 nums[l] < nums[mid]：当只剩 2 个元素 [3, 1], target=1 时 l==mid，会误入 else 分支导致 r=mid-1 错失答案！",
            "区间端点比较漏掉 nums[l] <= target 或 target <= nums[r] 的等号，会漏掉刚好位于 l 或 r 的目标值。",
        ],
        "anim": {
            "kind": "array_ptr",
            "title": "nums = [4, 5, 6, 7, 0, 1, 2], target = 0",
            "steps": [
                {
                    "line": 7,
                    "desc": "l=0(4), r=6(2), mid=3(7)：左半 [4,5,6,7] 有序，但 0 ∉ [4, 7)，丢弃左半 l->4！",
                    "items": ["4", "5", "6", "7", "0", "1", "2"],
                    "pointers": {"l": 0, "mid": 3, "r": 6},
                    "highlight": [0, 1, 2, 3],
                    "done": [],
                    "auxTitle": "有序半边判断",
                    "auxItems": ["左半[4..7]有序", "0不在左半 -> 搜右"],
                    "vars": {"l": 0, "mid": 3, "r": 6},
                },
                {
                    "line": 7,
                    "desc": "l=4(0), r=6(2), mid=5(1)：左半 [0, 1] 有序且 0 ∈ [0, 1)，收缩右边界 r->4！",
                    "items": ["4", "5", "6", "7", "0", "1", "2"],
                    "pointers": {"l": 4, "mid": 5, "r": 6},
                    "highlight": [4, 5],
                    "done": [],
                    "auxTitle": "有序半边判断",
                    "auxItems": ["左半[0..1]有序", "0∈[0,1) -> 搜左"],
                    "vars": {"l": 4, "mid": 5, "r": 6},
                },
                {
                    "line": 5,
                    "desc": "l=4, r=4, mid=4：nums[4] == 0，精准命中 target！",
                    "items": ["4", "5", "6", "7", "0", "1", "2"],
                    "pointers": {"l": 4, "mid": 4, "r": 4},
                    "highlight": [4],
                    "done": [4],
                    "auxTitle": "命中目标",
                    "auxItems": ["nums[4] == 0"],
                    "vars": {"mid": 4},
                },
                {
                    "line": 6,
                    "desc": "返回下标 4，全程 O(log N) 完成搜索！",
                    "items": ["4", "5", "6", "7", "0", "1", "2"],
                    "pointers": {"hit": 4},
                    "highlight": [],
                    "done": [4],
                    "auxTitle": "返回值",
                    "auxItems": ["4"],
                    "vars": {"ans": 4},
                },
            ],
        },
    },
    "W05-153 旋转数组最小值": {
        "lc": "LC 153",
        "title": "寻找旋转排序数组中的最小值",
        "difficulty": "中等",
        "pattern": "与右端点比较的二分收敛",
        "intuition": "旋转数组由两段递增序列拼接，最小值就在断崖起点。把 nums[mid] 和当前右端点 nums[r] 比较：若 nums[mid] > nums[r]，说明 mid 还在左侧高台，最小值严格在 mid 右边；否则 mid 已经在右侧低谷，最小值在 [l..mid] 中。",
        "complexity": {"time": "O(log N)", "space": "O(1)"},
        "code": (
            "def find_min(nums: list[int]) -> int:\n"
            "    l, r = 0, len(nums) - 1\n"
            "    while l < r:\n"
            "        mid = l + (r - l) // 2\n"
            "        if nums[mid] > nums[r]:\n"
            "            l = mid + 1\n"
            "        else:\n"
            "            r = mid\n"
            "    return nums[l]"
        ),
        "lineNotes": [
            {"line": 3, "text": "用 l < r 而非 l <= r，因为收缩右边界时 r = mid（保留 mid）"},
            {"line": 5, "text": "拿 nums[mid] 与右端点 nums[r] 比，能统一兼容「未旋转的纯递增数组」"},
            {"line": 6, "text": "nums[mid] > nums[r] 说明 mid 绝不可能是最小值，放心 l = mid + 1"},
            {"line": 8, "text": "nums[mid] <= nums[r] 时 mid 本身可能就是最小值，令 r = mid 保留它"},
        ],
        "pitfalls": [
            "拿 nums[mid] 与左端点 nums[l] 比较会在数组完全未旋转（如 [1, 2, 3, 4]）时失效，而与右端点 nums[r] 比较天然兼容未旋转场景。",
            "写成 r = mid - 1 会把刚好落在 mid 的最小值直接扔掉；写成 while l <= r 则会在 l==r 时死循环。",
        ],
        "anim": {
            "kind": "array_ptr",
            "title": "nums = [4, 5, 6, 7, 0, 1, 2]",
            "steps": [
                {
                    "line": 5,
                    "desc": "l=0, r=6(2), mid=3(7)：7 > 2 说明 mid 在高台，最小值必在右侧 -> l = 4。",
                    "items": ["4", "5", "6", "7", "0", "1", "2"],
                    "pointers": {"l": 0, "mid": 3, "r": 6},
                    "highlight": [3, 6],
                    "done": [],
                    "vars": {"mid_v": 7, "r_v": 2},
                },
                {
                    "line": 8,
                    "desc": "l=4, r=6(2), mid=5(1)：1 <= 2 说明 mid 在低谷，保留 mid 收缩 r = 5。",
                    "items": ["4", "5", "6", "7", "0", "1", "2"],
                    "pointers": {"l": 4, "mid": 5, "r": 6},
                    "highlight": [5, 6],
                    "done": [],
                    "vars": {"mid_v": 1, "r_v": 2},
                },
                {
                    "line": 8,
                    "desc": "l=4, r=5(1), mid=4(0)：0 <= 1，继续收缩 r = mid = 4。",
                    "items": ["4", "5", "6", "7", "0", "1", "2"],
                    "pointers": {"l": 4, "mid": 4, "r": 5},
                    "highlight": [4, 5],
                    "done": [],
                    "vars": {"mid_v": 0, "r_v": 1},
                },
                {
                    "line": 9,
                    "desc": "l == r == 4 退出循环，收敛到断崖最低点 nums[4] = 0！",
                    "items": ["4", "5", "6", "7", "0", "1", "2"],
                    "pointers": {"min": 4},
                    "highlight": [4],
                    "done": [4],
                    "auxTitle": "最小值",
                    "auxItems": ["nums[4] = 0"],
                    "vars": {"ans": 0},
                },
            ],
        },
    },
}
