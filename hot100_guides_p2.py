"""Hot 100 & interview drill guides (Part 2: W06–W12, 45 items)."""

from __future__ import annotations

HOT100_GUIDES_P2: dict[str, dict] = {
    # =========================================================================
    # W06: 回溯 & 进阶链表 (9 items)
    # =========================================================================
    "W06-46 全排列": {
        "lc": "LC 46",
        "title": "全排列",
        "difficulty": "中等",
        "pattern": "回溯决策树 + used 数组",
        "intuition": "把排列看成逐位填坑：每一层枚举所有未使用的元素放入 path，填满 N 个位置就收集快照，递归返回时弹出并恢复 used 状态。",
        "complexity": {"time": "O(N * N!)", "space": "O(N)"},
        "code": """\
def permute(nums: list[int]) -> list[list[int]]:
    res: list[list[int]] = []
    path: list[int] = []
    used = [False] * len(nums)

    def dfs() -> None:
        if len(path) == len(nums):
            res.append(path.copy())
            return
        for i, x in enumerate(nums):
            if used[i]:
                continue
            used[i] = True
            path.append(x)
            dfs()
            path.pop()
            used[i] = False

    dfs()
    return res""",
        "lineNotes": [
            {"line": 4, "text": "used 布尔数组以 O(1) 判断下标 i 是否已在当前路径中"},
            {"line": 7, "text": "路径长度等于原数组长度时到达叶子节点，必须拷贝 path.copy()"},
            {"line": 13, "text": "做选择：标记已用并将元素压入当前路径"},
            {"line": 16, "text": "撤销选择：对称弹栈并重置 used[i]，避免污染同层其他分支"},
        ],
        "pitfalls": [
            "直接 res.append(path) 会存入同一列表引用，回溯清空后最终结果全变成空列表。",
            "若题目含重复元素（LC 47），需先排序并在同层用 i > 0 and nums[i] == nums[i-1] and not used[i-1] 剪枝。",
        ],
        "anim": {
            "kind": "backtrack",
            "title": "nums = [1, 2, 3] 回溯生成排列",
            "steps": [
                {
                    "items": [1, 2, 3],
                    "highlight": [0],
                    "done": [],
                    "auxTitle": "当前路径 path",
                    "auxItems": [1],
                    "results": [],
                    "vars": {"depth": 1, "used": "[T,F,F]"},
                    "line": 14,
                    "desc": "第 1 层选择 1，标记 used[0]=True，进入下一层递归",
                },
                {
                    "items": [1, 2, 3],
                    "highlight": [1],
                    "done": [0],
                    "auxTitle": "当前路径 path",
                    "auxItems": [1, 2],
                    "results": [],
                    "vars": {"depth": 2, "used": "[T,T,F]"},
                    "line": 14,
                    "desc": "跳过已用的 1，第 2 层选择 2，path 变为 [1, 2]",
                },
                {
                    "items": [1, 2, 3],
                    "highlight": [2],
                    "done": [0, 1],
                    "auxTitle": "当前路径 path",
                    "auxItems": [1, 2, 3],
                    "results": ["[1,2,3]"],
                    "vars": {"depth": 3, "used": "[T,T,T]"},
                    "line": 8,
                    "desc": "第 3 层选 3 后 len(path)==3，拷贝收集完整排列 [1, 2, 3]",
                },
                {
                    "items": [1, 2, 3],
                    "highlight": [2],
                    "done": [0],
                    "auxTitle": "当前路径 path",
                    "auxItems": [1, 3],
                    "results": ["[1,2,3]"],
                    "vars": {"depth": 2, "used": "[T,F,T]"},
                    "line": 16,
                    "desc": "依次回溯弹出 3 和 2，在第 2 层改选 3，探索新分支",
                },
                {
                    "items": [1, 2, 3],
                    "highlight": [1],
                    "done": [0, 2],
                    "auxTitle": "当前路径 path",
                    "auxItems": [1, 3, 2],
                    "results": ["[1,2,3]", "[1,3,2]"],
                    "vars": {"depth": 3, "used": "[T,T,T]"},
                    "line": 8,
                    "desc": "第 3 层补入 2，收集第二个排列 [1, 3, 2]，继续回溯其余分支",
                },
            ],
        },
    },
    "W06-78 子集": {
        "lc": "LC 78",
        "title": "子集",
        "difficulty": "中等",
        "pattern": "回溯 + start 指针去重",
        "intuition": "子集问题不要求填满长度，递归树的每个节点都是合法答案；用 start 限制后续只能向右选，天然避免重复组合。",
        "complexity": {"time": "O(N * 2^N)", "space": "O(N)"},
        "code": """\
def subsets(nums: list[int]) -> list[list[int]]:
    res: list[list[int]] = []
    path: list[int] = []

    def dfs(start: int) -> None:
        res.append(path.copy())
        for i in range(start, len(nums)):
            path.append(nums[i])
            dfs(i + 1)
            path.pop()

    dfs(0)
    return res""",
        "lineNotes": [
            {"line": 6, "text": "前序位置立即收集当前 path，涵盖空集到全集所有节点"},
            {"line": 7, "text": "只从 start 开始枚举，确保组合内部严格递增不重复"},
            {"line": 9, "text": "下一层从 i + 1 起步，每个元素最多选一次"},
            {"line": 10, "text": "递归返回后弹出末尾元素，恢复现场"},
        ],
        "pitfalls": [
            "误写成 dfs(start + 1) 而非 dfs(i + 1)，会导致同一元素被重复选取并生成重复子集。",
            "忘记在进入 dfs 时无条件收集空集 []，只在叶子收集会漏掉所有中间长度子集。",
        ],
        "anim": {
            "kind": "backtrack",
            "title": "nums = [1, 2, 3] 逐层收集子集",
            "steps": [
                {
                    "items": [1, 2, 3],
                    "highlight": [],
                    "done": [],
                    "auxTitle": "当前路径 path",
                    "auxItems": [],
                    "results": ["[]"],
                    "vars": {"start": 0},
                    "line": 6,
                    "desc": "进入 dfs(0)，先收集空集 []",
                },
                {
                    "items": [1, 2, 3],
                    "highlight": [0],
                    "done": [],
                    "auxTitle": "当前路径 path",
                    "auxItems": [1],
                    "results": ["[]", "[1]"],
                    "vars": {"start": 1, "i": 0},
                    "line": 8,
                    "desc": "选入 1 后进入 dfs(1)，收集子集 [1]",
                },
                {
                    "items": [1, 2, 3],
                    "highlight": [1],
                    "done": [0],
                    "auxTitle": "当前路径 path",
                    "auxItems": [1, 2],
                    "results": ["[]", "[1]", "[1,2]"],
                    "vars": {"start": 2, "i": 1},
                    "line": 8,
                    "desc": "继续向右选 2，进入 dfs(2)，收集 [1, 2]",
                },
                {
                    "items": [1, 2, 3],
                    "highlight": [2],
                    "done": [0, 1],
                    "auxTitle": "当前路径 path",
                    "auxItems": [1, 2, 3],
                    "results": ["[]", "[1]", "[1,2]", "[1,2,3]"],
                    "vars": {"start": 3, "i": 2},
                    "line": 6,
                    "desc": "选入 3，到达末端收集 [1, 2, 3]，随后循环为空开始回溯",
                },
                {
                    "items": [1, 2, 3],
                    "highlight": [2],
                    "done": [0],
                    "auxTitle": "当前路径 path",
                    "auxItems": [1, 3],
                    "results": ["[]", "[1]", "[1,2]", "[1,2,3]", "[1,3]"],
                    "vars": {"start": 3, "i": 2},
                    "line": 10,
                    "desc": "回溯弹出 3 和 2，在 dfs(1) 中改选 3，收集 [1, 3]",
                },
            ],
        },
    },
    "W06-17 电话号码字母组合": {
        "lc": "LC 17",
        "title": "电话号码字母组合",
        "difficulty": "中等",
        "pattern": "多集合笛卡尔积回溯",
        "intuition": "第 idx 层递归只负责从 digits[idx] 对应的候选字母里挑一个字符，拼满 len(digits) 层即得到一个合法组合。",
        "complexity": {"time": "O(N * 4^N)", "space": "O(N)"},
        "code": """\
def letter_combinations(digits: str) -> list[str]:
    if not digits:
        return []
    phone = {
        "2": "abc", "3": "def", "4": "ghi", "5": "jkl",
        "6": "mno", "7": "pqrs", "8": "tuv", "9": "wxyz",
    }
    res: list[str] = []
    path: list[str] = []

    def dfs(idx: int) -> None:
        if idx == len(digits):
            res.append("".join(path))
            return
        for ch in phone[digits[idx]]:
            path.append(ch)
            dfs(idx + 1)
            path.pop()

    dfs(0)
    return res""",
        "lineNotes": [
            {"line": 2, "text": "特判空字符串直接返回 []，避免误产出 ['']"},
            {"line": 12, "text": "下标走到 digits 末尾时用 ''.join(path) 生成字符串"},
            {"line": 15, "text": "当前层只遍历 digits[idx] 对应的 3~4 个字母"},
            {"line": 17, "text": "递归推进到下一位数字 idx + 1，返回后弹栈恢复"},
        ],
        "pitfalls": [
            "忘记处理 digits == ''，直接跑 dfs(0) 会返回 [''] 而不是题目要求的 []。",
            "数字 7 和 9 分别对应 4 个字母（pqrs / wxyz），手写映射表时容易漏掉 s 或 z。",
        ],
        "anim": {
            "kind": "backtrack",
            "title": 'digits = "23" (2->abc, 3->def)',
            "steps": [
                {
                    "items": ["2:abc", "3:def"],
                    "highlight": [0],
                    "done": [],
                    "auxTitle": "当前路径 path",
                    "auxItems": ["a"],
                    "results": [],
                    "vars": {"idx": 0, "ch": "a"},
                    "line": 16,
                    "desc": "第 0 位数字 '2' 选中字母 'a'，进入 dfs(1)",
                },
                {
                    "items": ["2:abc", "3:def"],
                    "highlight": [1],
                    "done": [0],
                    "auxTitle": "当前路径 path",
                    "auxItems": ["a", "d"],
                    "results": ["ad"],
                    "vars": {"idx": 2, "ch": "d"},
                    "line": 13,
                    "desc": "第 1 位数字 '3' 选 'd'，达到长度 2，收集 'ad'",
                },
                {
                    "items": ["2:abc", "3:def"],
                    "highlight": [1],
                    "done": [0],
                    "auxTitle": "当前路径 path",
                    "auxItems": ["a", "e"],
                    "results": ["ad", "ae"],
                    "vars": {"idx": 2, "ch": "e"},
                    "line": 13,
                    "desc": "弹出 'd' 换选 'e'，收集 'ae'",
                },
                {
                    "items": ["2:abc", "3:def"],
                    "highlight": [1],
                    "done": [0],
                    "auxTitle": "当前路径 path",
                    "auxItems": ["a", "f"],
                    "results": ["ad", "ae", "af"],
                    "vars": {"idx": 2, "ch": "f"},
                    "line": 13,
                    "desc": "弹出 'e' 换选 'f'，收集 'af'，随后回溯到第 0 位",
                },
                {
                    "items": ["2:abc", "3:def"],
                    "highlight": [0],
                    "done": [],
                    "auxTitle": "当前路径 path",
                    "auxItems": ["b"],
                    "results": ["ad", "ae", "af"],
                    "vars": {"idx": 0, "ch": "b"},
                    "line": 18,
                    "desc": "弹出 'a'，第 0 位切换到 'b'，开启 'bd'/'be'/'bf' 分支",
                },
            ],
        },
    },
    "W06-39 组合总和": {
        "lc": "LC 39",
        "title": "组合总和",
        "difficulty": "中等",
        "pattern": "可复选组合回溯 + 排序剪枝",
        "intuition": "先排序，递归时传 start 并允许下一层继续传 i 实现同一数字无限复用；一旦当前数字超过剩余目标 remain，后续更大数字直接 break 剪枝。",
        "complexity": {"time": "O(S)（指数级，剪枝后远小于 N^(T/min)）", "space": "O(T / min)"},
        "code": """\
def combination_sum(candidates: list[int], target: int) -> list[list[int]]:
    candidates.sort()
    res: list[list[int]] = []
    path: list[int] = []

    def dfs(start: int, remain: int) -> None:
        if remain == 0:
            res.append(path.copy())
            return
        for i in range(start, len(candidates)):
            x = candidates[i]
            if x > remain:
                break
            path.append(x)
            dfs(i, remain - x)
            path.pop()

    dfs(0, target)
    return res""",
        "lineNotes": [
            {"line": 2, "text": "升序排序后，才能在 x > remain 时安全 break 剪掉整段后缀"},
            {"line": 7, "text": "剩余和恰好减为 0 时记录合法组合"},
            {"line": 12, "text": "剪枝：当前候选值已大于剩余目标，后续元素更大无需尝试"},
            {"line": 15, "text": "递归仍传 i 而非 i + 1，允许重复使用 candidates[i] 且不走回头路"},
        ],
        "pitfalls": [
            "每层都从 0 开始枚举会产生 [2,2,3] 和 [2,3,2] 这种排列重复，必须用 start 固定非降序。",
            "未排序就写 if x > remain: break 会漏掉排在后面的较小合法元素。",
        ],
        "anim": {
            "kind": "backtrack",
            "title": "candidates = [2, 3, 6], target = 7",
            "steps": [
                {
                    "items": [2, 3, 6],
                    "highlight": [0],
                    "done": [],
                    "auxTitle": "当前路径 path",
                    "auxItems": [2, 2],
                    "results": [],
                    "vars": {"start": 0, "remain": 3},
                    "line": 15,
                    "desc": "连续两次选择 2（可复选），剩余目标 remain = 7 - 4 = 3",
                },
                {
                    "items": [2, 3, 6],
                    "highlight": [0],
                    "done": [],
                    "auxTitle": "当前路径 path",
                    "auxItems": [2, 2, 2],
                    "results": [],
                    "vars": {"start": 0, "remain": 1},
                    "line": 12,
                    "desc": "再选 2 后 remain = 1，最小候选 2 > 1 触发 break 剪枝",
                },
                {
                    "items": [2, 3, 6],
                    "highlight": [1],
                    "done": [0],
                    "auxTitle": "当前路径 path",
                    "auxItems": [2, 2, 3],
                    "results": ["[2,2,3]"],
                    "vars": {"start": 1, "remain": 0},
                    "line": 8,
                    "desc": "回溯弹出最后一个 2，改选 3，remain 归 0，收集 [2, 2, 3]",
                },
                {
                    "items": [2, 3, 6],
                    "highlight": [1],
                    "done": [0],
                    "auxTitle": "当前路径 path",
                    "auxItems": [2, 3],
                    "results": ["[2,2,3]"],
                    "vars": {"start": 1, "remain": 2},
                    "line": 12,
                    "desc": "回溯到 [2] 后尝试 3，remain = 2 < 3，直接剪枝返回",
                },
                {
                    "items": [2, 3, 6],
                    "highlight": [2],
                    "done": [0, 1],
                    "auxTitle": "当前路径 path",
                    "auxItems": [6],
                    "results": ["[2,2,3]"],
                    "vars": {"start": 2, "remain": 1},
                    "line": 12,
                    "desc": "顶层尝试 6 后 remain = 1 < 6 剪枝，全树结束返回 [[2,2,3]]",
                },
            ],
        },
    },
    "W06-22 括号生成": {
        "lc": "LC 22",
        "title": "括号生成",
        "difficulty": "中等",
        "pattern": "带约束回溯（左/右括号计数）",
        "intuition": "随时维护已放的左括号数 left 和右括号数 right：只要 left < n 就能放 '('，只要 right < left 就能放 ')'，生成的每条路径天然合法。",
        "complexity": {"time": "O(4^N / sqrt(N))（卡特兰数）", "space": "O(N)"},
        "code": """\
def generate_parenthesis(n: int) -> list[str]:
    res: list[str] = []
    path: list[str] = []

    def dfs(left: int, right: int) -> None:
        if len(path) == 2 * n:
            res.append("".join(path))
            return
        if left < n:
            path.append("(")
            dfs(left + 1, right)
            path.pop()
        if right < left:
            path.append(")")
            dfs(left, right + 1)
            path.pop()

    dfs(0, 0)
    return res""",
        "lineNotes": [
            {"line": 6, "text": "放满 2n 个字符即得合法括号串，无需再额外校验有效性"},
            {"line": 9, "text": "左括号配额未用完时可以继续放 '('"},
            {"line": 13, "text": "关键不变量：只有已放左括号多于右括号时才允许放 ')'"},
            {"line": 16, "text": "每次分支结束后弹出字符，复用同一个 path 列表"},
        ],
        "pitfalls": [
            "把右括号条件错写成 right < n，会生成 '())(' 这类前缀右括号多于左括号的非法串。",
            "先枚举 2^(2n) 种再校验合法性，在面试中会被追问如何边生成边剪枝。",
        ],
        "anim": {
            "kind": "backtrack",
            "title": "n = 2 生成全部合法括号",
            "steps": [
                {
                    "items": ["(", ")"],
                    "highlight": [0],
                    "done": [],
                    "auxTitle": "当前路径 path",
                    "auxItems": ["("],
                    "results": [],
                    "vars": {"left": 1, "right": 0},
                    "line": 10,
                    "desc": "初始 left=0, right=0，只能放 '('，path=['(']",
                },
                {
                    "items": ["(", ")"],
                    "highlight": [0],
                    "done": [],
                    "auxTitle": "当前路径 path",
                    "auxItems": ["(", "("],
                    "results": [],
                    "vars": {"left": 2, "right": 0},
                    "line": 10,
                    "desc": "left=1 < 2，继续放 '('，左括号用尽",
                },
                {
                    "items": ["(", ")"],
                    "highlight": [1],
                    "done": [0],
                    "auxTitle": "当前路径 path",
                    "auxItems": ["(", "(", ")", ")"],
                    "results": ["(())"],
                    "vars": {"left": 2, "right": 2},
                    "line": 7,
                    "desc": "连续两次满足 right < left 补入 ')'，收集 '(())'",
                },
                {
                    "items": ["(", ")"],
                    "highlight": [1],
                    "done": [],
                    "auxTitle": "当前路径 path",
                    "auxItems": ["(", ")"],
                    "results": ["(())"],
                    "vars": {"left": 1, "right": 1},
                    "line": 14,
                    "desc": "回溯到 ['('] 后走右分支放 ')'，path=['(', ')']",
                },
                {
                    "items": ["(", ")"],
                    "highlight": [1],
                    "done": [0, 1],
                    "auxTitle": "当前路径 path",
                    "auxItems": ["(", ")", "(", ")"],
                    "results": ["(())", "()()"],
                    "vars": {"left": 2, "right": 2},
                    "line": 7,
                    "desc": "先放 '(' 再放 ')'，收集 '()()'，全部合法组合生成完毕",
                },
            ],
        },
    },
    "W06-79 单词搜索": {
        "lc": "LC 79",
        "title": "单词搜索",
        "difficulty": "中等",
        "pattern": "网格 DFS + 原地标记回溯",
        "intuition": "枚举网格每个格子作起点，沿上下左右匹配 word[k]；进入格子时临时改为 '#' 防止回头，四个方向都失败后再还原字符。",
        "complexity": {"time": "O(M * N * 3^L)", "space": "O(L)"},
        "code": """\
def exist(board: list[list[str]], word: str) -> bool:
    m, n = len(board), len(board[0])

    def dfs(r: int, c: int, k: int) -> bool:
        if board[r][c] != word[k]:
            return False
        if k == len(word) - 1:
            return True
        ch, board[r][c] = board[r][c], "#"
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < m and 0 <= nc < n and dfs(nr, nc, k + 1):
                board[r][c] = ch
                return True
        board[r][c] = ch
        return False

    return any(dfs(r, c, 0) for r in range(m) for c in range(n))""",
        "lineNotes": [
            {"line": 5, "text": "字符不匹配（或已标记为 '#'）立刻剪枝返回 False"},
            {"line": 7, "text": "先确认字符相等，再判断已到末位 k == len(word) - 1，兼容单字符网格"},
            {"line": 9, "text": "原地置为 '#' 标记已访问，省去额外 visited 矩阵"},
            {"line": 15, "text": "无论成功还是失败退出前都恢复原字符，保持入参纯净"},
        ],
        "pitfalls": [
            "单格网格 board=[['A']], word='A' 时，若在循环内才判 k == len(word) 会因四方向全越界误判 False。",
            "找到路径提前 return True 前忘记还原 board，虽然本题不影响结果，但面试中修改入参不恢复容易扣分。",
        ],
        "anim": {
            "kind": "backtrack",
            "title": 'board = [["A","B"],["C","D"]], word = "ABD"',
            "steps": [
                {
                    "items": ["(0,0)A", "(0,1)B", "(1,0)C", "(1,1)D"],
                    "highlight": [0],
                    "done": [],
                    "auxTitle": "已匹配路径",
                    "auxItems": ["(0,0)A"],
                    "results": [],
                    "vars": {"k": 0, "need": "A"},
                    "line": 9,
                    "desc": "起点 (0,0) 命中 'A'，原地置 '#' 防回头，准备探索邻居",
                },
                {
                    "items": ["(0,0)#", "(0,1)B", "(1,0)C", "(1,1)D"],
                    "highlight": [2],
                    "done": [0],
                    "auxTitle": "已匹配路径",
                    "auxItems": ["(0,0)A"],
                    "results": [],
                    "vars": {"k": 1, "need": "B", "try": "(1,0)C"},
                    "line": 5,
                    "desc": "先向下试探 (1,0) 字符 'C' != 'B'，立刻剪枝返回 False",
                },
                {
                    "items": ["(0,0)#", "(0,1)#", "(1,0)C", "(1,1)D"],
                    "highlight": [1],
                    "done": [0],
                    "auxTitle": "已匹配路径",
                    "auxItems": ["(0,0)A", "(0,1)B"],
                    "results": [],
                    "vars": {"k": 1, "need": "B", "try": "(0,1)B"},
                    "line": 9,
                    "desc": "改向右试探 (0,1) 命中 'B'，标记 '#' 后继续搜 k=2",
                },
                {
                    "items": ["(0,0)#", "(0,1)#", "(1,0)C", "(1,1)D"],
                    "highlight": [3],
                    "done": [0, 1],
                    "auxTitle": "已匹配路径",
                    "auxItems": ["(0,0)A", "(0,1)B", "(1,1)D"],
                    "results": ["True: A->B->D"],
                    "vars": {"k": 2, "need": "D", "try": "(1,1)D"},
                    "line": 8,
                    "desc": "向下到 (1,1) 命中末位字符 'D'，k==len(word)-1 返回 True",
                },
            ],
        },
    },
    "W06-131 分割回文串": {
        "lc": "LC 131",
        "title": "分割回文串",
        "difficulty": "中等",
        "pattern": "切片回溯 + 回文剪枝",
        "intuition": "把字符串分割看成在字符缝隙处落刀：从 start 出发枚举结束下标 end，仅当 s[start:end+1] 是回文串才切下并递归剩余后缀。",
        "complexity": {"time": "O(N * 2^N)", "space": "O(N)"},
        "code": """\
def partition(s: str) -> list[list[str]]:
    res: list[list[str]] = []
    path: list[str] = []

    def dfs(start: int) -> None:
        if start == len(s):
            res.append(path.copy())
            return
        for end in range(start, len(s)):
            sub = s[start : end + 1]
            if sub != sub[::-1]:
                continue
            path.append(sub)
            dfs(end + 1)
            path.pop()

    dfs(0)
    return res""",
        "lineNotes": [
            {"line": 6, "text": "起点推进到 len(s) 说明整个字符串都已合法切完"},
            {"line": 10, "text": "截取左闭右开子串 s[start : end + 1] 作为当前段"},
            {"line": 11, "text": "非回文段直接跳过，提前剪掉整棵子树"},
            {"line": 14, "text": "下一刀从 end + 1 开始，返回时 pop 恢复 path"},
        ],
        "pitfalls": [
            "切片右端点漏加 1（写成 s[start:end]），会导致切出空串并陷入无限递归。",
            "若字符串较长且频繁判断回文，可先用 O(N^2) DP 预处理 is_pal[i][j] 表实现 O(1) 查询。",
        ],
        "anim": {
            "kind": "backtrack",
            "title": 's = "aab" 枚举回文切分',
            "steps": [
                {
                    "items": ["a(0)", "a(1)", "b(2)"],
                    "highlight": [0],
                    "done": [],
                    "auxTitle": "当前切分 path",
                    "auxItems": ["a"],
                    "results": [],
                    "vars": {"start": 0, "end": 0, "sub": "a"},
                    "line": 13,
                    "desc": "从 0 切出 'a'（回文），进入 dfs(1)",
                },
                {
                    "items": ["a(0)", "a(1)", "b(2)"],
                    "highlight": [1],
                    "done": [0],
                    "auxTitle": "当前切分 path",
                    "auxItems": ["a", "a"],
                    "results": [],
                    "vars": {"start": 1, "end": 1, "sub": "a"},
                    "line": 13,
                    "desc": "从 1 切出 'a'（回文），进入 dfs(2)",
                },
                {
                    "items": ["a(0)", "a(1)", "b(2)"],
                    "highlight": [2],
                    "done": [0, 1],
                    "auxTitle": "当前切分 path",
                    "auxItems": ["a", "a", "b"],
                    "results": ['["a","a","b"]'],
                    "vars": {"start": 3, "sub": "b"},
                    "line": 7,
                    "desc": "从 2 切出 'b' 到达末尾，收集第一种方案 ['a','a','b']",
                },
                {
                    "items": ["a(0)", "a(1)", "b(2)"],
                    "highlight": [0, 1],
                    "done": [],
                    "auxTitle": "当前切分 path",
                    "auxItems": ["aa"],
                    "results": ['["a","a","b"]'],
                    "vars": {"start": 0, "end": 1, "sub": "aa"},
                    "line": 13,
                    "desc": "回溯到 start=0（'ab' 非回文跳过），改切出 'aa'，进入 dfs(2)",
                },
                {
                    "items": ["a(0)", "a(1)", "b(2)"],
                    "highlight": [2],
                    "done": [0, 1],
                    "auxTitle": "当前切分 path",
                    "auxItems": ["aa", "b"],
                    "results": ['["a","a","b"]', '["aa","b"]'],
                    "vars": {"start": 3, "sub": "b"},
                    "line": 7,
                    "desc": "补切 'b' 到达末尾，收集第二种方案 ['aa','b']",
                },
            ],
        },
    },
    "W06-24 两两交换链表节点": {
        "lc": "LC 24",
        "title": "两两交换链表节点",
        "difficulty": "中等",
        "pattern": "哑节点 Dummy + 三指针重连",
        "intuition": "在头节点前挂一个 dummy 哨兵，每次锁定前驱 prev 和后面一对节点 a、b，按 prev->b、a->b.next、b->a 三步重连，再把 prev 移到 a。",
        "complexity": {"time": "O(N)", "space": "O(1)"},
        "code": """\
class ListNode:
    def __init__(self, val: int = 0, next: "ListNode | None" = None):
        self.val = val
        self.next = next

def swap_pairs(head: ListNode | None) -> ListNode | None:
    dummy = ListNode(0, head)
    prev = dummy
    while prev.next and prev.next.next:
        a = prev.next
        b = a.next
        prev.next = b
        a.next = b.next
        b.next = a
        prev = a
    return dummy.next""",
        "lineNotes": [
            {"line": 7, "text": "dummy 哨兵统一头节点与中间节点的交换逻辑"},
            {"line": 9, "text": "必须同时存在至少两个后续节点才执行成对交换"},
            {"line": 12, "text": "三步重连顺序固定：先接 prev->b，再保住 a->b.next，最后 b->a"},
            {"line": 15, "text": "交换后 a 成了这一对的尾节点，正好作为下一对的前驱 prev"},
        ],
        "pitfalls": [
            "先改 b.next = a 会丢失原 b.next 引用，导致链表后半段断裂或成环。",
            "忘记推进 prev = a 而写成 prev = b，下一轮又把刚换好的节点重换一遍甚至死循环。",
        ],
        "anim": {
            "kind": "linked_list",
            "title": "1 -> 2 -> 3 -> 4 两两交换",
            "steps": [
                {
                    "items": ["D", "1", "2", "3", "4"],
                    "pointers": {"prev": 0, "a": 1, "b": 2},
                    "highlight": [1, 2],
                    "done": [],
                    "vars": {"pair": "(1, 2)"},
                    "line": 10,
                    "desc": "初始化 dummy(D)，锁定第一对节点 a=1, b=2",
                },
                {
                    "items": ["D", "2", "1", "3", "4"],
                    "pointers": {"prev": 0, "b": 1, "a": 2},
                    "highlight": [1, 2],
                    "done": [1, 2],
                    "vars": {"link": "D->2->1->3"},
                    "line": 14,
                    "desc": "重连 D->2, 1->3, 2->1，完成第一对翻转",
                },
                {
                    "items": ["D", "2", "1", "3", "4"],
                    "pointers": {"prev": 2, "a": 3, "b": 4},
                    "highlight": [3, 4],
                    "done": [1, 2],
                    "vars": {"pair": "(3, 4)"},
                    "line": 15,
                    "desc": "prev 推进到节点 1，锁定第二对节点 a=3, b=4",
                },
                {
                    "items": ["D", "2", "1", "4", "3"],
                    "pointers": {"prev": 4},
                    "highlight": [3, 4],
                    "done": [1, 2, 3, 4],
                    "vars": {"result": "2->1->4->3"},
                    "line": 16,
                    "desc": "完成 3 与 4 交换并推进 prev=3，后续不足 2 个节点，返回 dummy.next",
                },
            ],
        },
    },
    "W06-138 随机链表的复制": {
        "lc": "LC 138",
        "title": "随机链表的复制",
        "difficulty": "中等",
        "pattern": "哈希表旧->新节点映射（两遍扫描）",
        "intuition": "random 指针可能指向尚未遍历到的节点，因此第一遍先创建全部新节点并存入 mp[old]=new，第二遍再统一把 next 和 random 映射到对应新节点。",
        "complexity": {"time": "O(N)", "space": "O(N)"},
        "code": """\
class Node:
    def __init__(self, x: int, next: "Node | None" = None, random: "Node | None" = None):
        self.val = x
        self.next = next
        self.random = random

def copy_random_list(head: Node | None) -> Node | None:
    if not head:
        return None
    mp: dict[Node, Node] = {}
    cur = head
    while cur:
        mp[cur] = Node(cur.val)
        cur = cur.next
    cur = head
    while cur:
        mp[cur].next = mp.get(cur.next)
        mp[cur].random = mp.get(cur.random)
        cur = cur.next
    return mp[head]""",
        "lineNotes": [
            {"line": 10, "text": "用对象身份作 key 建立旧节点到克隆节点的映射表"},
            {"line": 13, "text": "第一遍只复制值创建独立新节点，不急着连指针"},
            {"line": 17, "text": "mp.get(None) 自动返回 None，省去对尾节点和空 random 的判空分支"},
            {"line": 20, "text": "返回新链表头节点 mp[head]"},
        ],
        "pitfalls": [
            "未特判 head is None，最后 return mp[head] 会触发 KeyError。",
            "若面试追问 O(1) 额外空间，可用交错节点法：把新节点插到旧节点后面，复制 random 后再拆成两条链表。",
        ],
        "anim": {
            "kind": "linked_list",
            "title": "7(r:None) -> 13(r:7) -> 11(r:13) 深拷贝",
            "steps": [
                {
                    "items": ["7", "13", "11"],
                    "pointers": {"cur": 0},
                    "highlight": [0],
                    "done": [],
                    "auxTitle": "映射 mp[old->new]",
                    "auxItems": ["7->7'"],
                    "vars": {"pass": 1},
                    "line": 13,
                    "desc": "第 1 遍：克隆节点 7 存入 mp[7]=7'",
                },
                {
                    "items": ["7", "13", "11"],
                    "pointers": {"cur": 2},
                    "highlight": [1, 2],
                    "done": [0, 1, 2],
                    "auxTitle": "映射 mp[old->new]",
                    "auxItems": ["7->7'", "13->13'", "11->11'"],
                    "vars": {"pass": 1},
                    "line": 13,
                    "desc": "第 1 遍完成：所有新节点 7'、13'、11' 均已建好",
                },
                {
                    "items": ["7'", "13'", "11'"],
                    "pointers": {"cur": 1},
                    "highlight": [1],
                    "done": [0],
                    "auxTitle": "当前连边",
                    "auxItems": ["13'.next=11'", "13'.rand=7'"],
                    "vars": {"pass": 2},
                    "line": 18,
                    "desc": "第 2 遍到 13：查表接好 13'.next=11' 与 13'.random=7'",
                },
                {
                    "items": ["7'", "13'", "11'"],
                    "pointers": {"cur": 2},
                    "highlight": [2],
                    "done": [0, 1, 2],
                    "auxTitle": "当前连边",
                    "auxItems": ["11'.next=None", "11'.rand=13'"],
                    "vars": {"pass": 2, "ret": "7'"},
                    "line": 20,
                    "desc": "连完 11' 的指针后深拷贝全部独立完成，返回 mp[head]=7'",
                },
            ],
        },
    },
    # =========================================================================
    # W07: 贪心 & 一维 DP (9 items)
    # =========================================================================
    "W07-121 买卖股票": {
        "lc": "LC 121",
        "title": "买卖股票的最佳时机",
        "difficulty": "简单",
        "pattern": "一次遍历维护前缀最小值",
        "intuition": "枚举卖出日：只要记住今天之前的历史最低买入价 min_price，用 price - min_price 实时刷新最大利润即可。",
        "complexity": {"time": "O(N)", "space": "O(1)"},
        "code": """\
def max_profit(prices: list[int]) -> int:
    min_price = float("inf")
    best = 0
    for price in prices:
        if price < min_price:
            min_price = price
        elif price - min_price > best:
            best = price - min_price
    return int(best)""",
        "lineNotes": [
            {"line": 2, "text": "用正无穷初始化历史最低买入价，保证第一天必更新"},
            {"line": 5, "text": "遇到更低价时只更新买入底价，不可能同时产生更高利润"},
            {"line": 7, "text": "否则尝试在今天卖出，刷新全局最大收益 best"},
        ],
        "pitfalls": [
            "若股价单调递减，不交易的收益是 0，best 必须初始化为 0 而不是负无穷。",
            "先求全数组最小值再求最大值会违反“先买后卖”的时间顺序约束。",
        ],
        "anim": {
            "kind": "array_ptr",
            "title": "prices = [7, 1, 5, 3, 6, 4]",
            "steps": [
                {
                    "items": [7, 1, 5, 3, 6, 4],
                    "pointers": {"i": 0},
                    "highlight": [0],
                    "done": [],
                    "vars": {"min_price": 7, "best": 0},
                    "line": 6,
                    "desc": "第 0 天价格 7 < inf，更新 min_price = 7",
                },
                {
                    "items": [7, 1, 5, 3, 6, 4],
                    "pointers": {"i": 1, "buy": 1},
                    "highlight": [1],
                    "done": [0],
                    "vars": {"min_price": 1, "best": 0},
                    "line": 6,
                    "desc": "第 1 天价格 1 更低，更新最佳买入价 min_price = 1",
                },
                {
                    "items": [7, 1, 5, 3, 6, 4],
                    "pointers": {"buy": 1, "i": 2},
                    "highlight": [2],
                    "done": [0, 1],
                    "vars": {"min_price": 1, "profit": 4, "best": 4},
                    "line": 8,
                    "desc": "第 2 天价格 5，卖出获利 5 - 1 = 4，刷新 best = 4",
                },
                {
                    "items": [7, 1, 5, 3, 6, 4],
                    "pointers": {"buy": 1, "i": 4},
                    "highlight": [4],
                    "done": [0, 1, 2, 3],
                    "vars": {"min_price": 1, "profit": 5, "best": 5},
                    "line": 8,
                    "desc": "跳过价格 3 后到第 4 天价格 6，获利 6 - 1 = 5，刷新 best = 5",
                },
                {
                    "items": [7, 1, 5, 3, 6, 4],
                    "pointers": {"buy": 1, "i": 5},
                    "highlight": [5],
                    "done": [0, 1, 2, 3, 4, 5],
                    "vars": {"min_price": 1, "best": 5},
                    "line": 9,
                    "desc": "第 5 天价格 4 获利 3 < 5，遍历结束返回最大利润 5",
                },
            ],
        },
    },
    "W07-55/45 跳跃游戏 I/II": {
        "lc": "LC 55 / 45",
        "title": "跳跃游戏 I / II",
        "difficulty": "中等",
        "pattern": "贪心维护最远可达边界",
        "intuition": "把每一跳能覆盖的区间看作一层：在当前层边界 end 内不断扩展下一跳最远位置 farthest；LC 55 只需判断能否覆盖终点，LC 45 每次走到 end 就步数 +1 并切到下一层。",
        "complexity": {"time": "O(N)", "space": "O(1)"},
        "code": """\
def jump(nums: list[int]) -> int:
    steps = 0
    end = 0
    farthest = 0
    for i in range(len(nums) - 1):
        farthest = max(farthest, i + nums[i])
        if i == end:
            if farthest <= end:
                return -1
            steps += 1
            end = farthest
    return steps""",
        "lineNotes": [
            {"line": 5, "text": "循环只到 len(nums) - 2，避免恰好落在终点时多加一跳"},
            {"line": 6, "text": "在当前跳覆盖范围内贪心探测下一跳能到的最远下标"},
            {"line": 8, "text": "兼容 LC 55 可达性判断：若边界无法前进说明不可达"},
            {"line": 10, "text": "抵达当前层右边界 end 时必须起跳一次，并将新边界设为 farthest"},
        ],
        "pitfalls": [
            "循环写成 range(len(nums)) 会在到达最后一个元素且 i == end 时错误多算一步。",
            "LC 55 若碰到中间有 0 挡路导致 i > farthest，必须立刻返回 False 而不能继续用后面的元素扩展。",
        ],
        "anim": {
            "kind": "array_ptr",
            "title": "nums = [2, 3, 1, 1, 4] 最少跳跃次数",
            "steps": [
                {
                    "items": [2, 3, 1, 1, 4],
                    "pointers": {"i": 0, "end": 0},
                    "highlight": [0],
                    "done": [],
                    "window": [0, 2],
                    "vars": {"farthest": 2, "end": 2, "steps": 1},
                    "line": 10,
                    "desc": "i=0 算得 farthest=0+2=2；触发 i==end，第 1 跳覆盖 [1..2]",
                },
                {
                    "items": [2, 3, 1, 1, 4],
                    "pointers": {"i": 1, "end": 2},
                    "highlight": [1],
                    "done": [0],
                    "window": [1, 2],
                    "vars": {"farthest": 4, "end": 2, "steps": 1},
                    "line": 6,
                    "desc": "i=1 时 1+3=4 刷新 farthest=4（已直达终点），暂未到边界继续扫",
                },
                {
                    "items": [2, 3, 1, 1, 4],
                    "pointers": {"i": 2, "end": 2},
                    "highlight": [2],
                    "done": [0, 1],
                    "window": [2, 4],
                    "vars": {"farthest": 4, "end": 4, "steps": 2},
                    "line": 10,
                    "desc": "i=2 到达当前边界 end=2，执行第 2 跳，新边界推进到 end=4",
                },
                {
                    "items": [2, 3, 1, 1, 4],
                    "pointers": {"i": 3, "end": 4},
                    "highlight": [3, 4],
                    "done": [0, 1, 2, 3, 4],
                    "window": [2, 4],
                    "vars": {"farthest": 4, "end": 4, "steps": 2},
                    "line": 12,
                    "desc": "i=3 未到边界且循环终止于 len-2，返回最少跳跃次数 2",
                },
            ],
        },
    },
    "W07-763 划分字母区间": {
        "lc": "LC 763",
        "title": "划分字母区间",
        "difficulty": "中等",
        "pattern": "最后出现下标 + 贪心截断",
        "intuition": "先记录每个字母最后一次出现的下标 last[ch]；扫描时不断把当前片段右边界 end 撑大到 max(end, last[ch])，当下标追上 end 时就立即切一刀。",
        "complexity": {"time": "O(N)", "space": "O(1)（26 个字母）"},
        "code": """\
def partition_labels(s: str) -> list[int]:
    last = {ch: i for i, ch in enumerate(s)}
    res: list[int] = []
    start = end = 0
    for i, ch in enumerate(s):
        end = max(end, last[ch])
        if i == end:
            res.append(end - start + 1)
            start = i + 1
    return res""",
        "lineNotes": [
            {"line": 2, "text": "字典推导式单遍覆盖，记录每个字符最靠右的下标"},
            {"line": 6, "text": "把当前字符的最远归宿纳入本段，保证同一字符不会跨段"},
            {"line": 7, "text": "当扫描指针追上最远边界，说明段内所有字符后续都不再出现"},
            {"line": 9, "text": "记录本段长度并把下一段起点置为 i + 1"},
        ],
        "pitfalls": [
            "计算区间长度时写成 end - start 漏掉 +1。",
            "忘记在切分后更新 start = i + 1，会导致后续区间长度把前面所有字符也算进去。",
        ],
        "anim": {
            "kind": "array_ptr",
            "title": 's = "ababcc" (last: a=2, b=3, c=5)',
            "steps": [
                {
                    "items": ["a", "b", "a", "b", "c", "c"],
                    "pointers": {"start": 0, "i": 0, "end": 2},
                    "highlight": [0],
                    "done": [],
                    "window": [0, 2],
                    "vars": {"ch": "a", "last": 2, "res": "[]"},
                    "line": 6,
                    "desc": "i=0 见 'a'，最远出现在 2，将当前段右边界撑到 end=2",
                },
                {
                    "items": ["a", "b", "a", "b", "c", "c"],
                    "pointers": {"start": 0, "i": 1, "end": 3},
                    "highlight": [1],
                    "done": [],
                    "window": [0, 3],
                    "vars": {"ch": "b", "last": 3, "res": "[]"},
                    "line": 6,
                    "desc": "i=1 见 'b'，最远出现在 3，继续把 end 扩展到 3",
                },
                {
                    "items": ["a", "b", "a", "b", "c", "c"],
                    "pointers": {"start": 0, "i": 3, "end": 3},
                    "highlight": [3],
                    "done": [0, 1, 2, 3],
                    "window": [0, 3],
                    "vars": {"len": 4, "res": "[4]"},
                    "line": 8,
                    "desc": "经过 i=2 后到达 i=3==end，切下第一段 'abab'（长度 4），start=4",
                },
                {
                    "items": ["a", "b", "a", "b", "c", "c"],
                    "pointers": {"start": 4, "i": 5, "end": 5},
                    "highlight": [4, 5],
                    "done": [0, 1, 2, 3, 4, 5],
                    "window": [4, 5],
                    "vars": {"len": 2, "res": "[4, 2]"},
                    "line": 8,
                    "desc": "i=4 见 'c' 设 end=5，走到 i=5==end 切下 'cc'（长度 2），返回 [4, 2]",
                },
            ],
        },
    },
    "W07-70 爬楼梯": {
        "lc": "LC 70",
        "title": "爬楼梯",
        "difficulty": "简单",
        "pattern": "线性 DP + 滚动变量降维",
        "intuition": "走到第 i 阶只能从第 i-1 阶跨 1 步或第 i-2 阶跨 2 步上来，因此 dp[i] = dp[i-1] + dp[i-2]，只保留最近两项即可 O(1) 空间求解。",
        "complexity": {"time": "O(N)", "space": "O(1)"},
        "code": """\
def climb_stairs(n: int) -> int:
    if n <= 2:
        return n
    prev2, prev1 = 1, 2
    for _ in range(3, n + 1):
        prev2, prev1 = prev1, prev2 + prev1
    return prev1""",
        "lineNotes": [
            {"line": 2, "text": "特判 n=1 返回 1、n=2 返回 2，防止初值越界"},
            {"line": 4, "text": "prev2 存 dp[i-2]，prev1 存 dp[i-1]"},
            {"line": 6, "text": "Python 元组并行赋值，一步滚动推进状态转移"},
        ],
        "pitfalls": [
            "循环次数多写或少写 1 次（range(3, n) 漏算第 n 阶），容易返回斐波那契错位项。",
            "直接写无记忆化递归会退化为 O(2^N) 指数时间导致超时。",
        ],
        "anim": {
            "kind": "array_ptr",
            "title": "n = 5 爬楼梯状态转移",
            "steps": [
                {
                    "items": [1, 2, "?", "?", "?"],
                    "pointers": {"prev2": 0, "prev1": 1},
                    "highlight": [0, 1],
                    "done": [0, 1],
                    "vars": {"prev2": 1, "prev1": 2},
                    "line": 4,
                    "desc": "初始化第 1 阶=1 种，第 2 阶=2 种",
                },
                {
                    "items": [1, 2, 3, "?", "?"],
                    "pointers": {"prev2": 1, "prev1": 2},
                    "highlight": [2],
                    "done": [0, 1, 2],
                    "vars": {"step": 3, "prev2": 2, "prev1": 3},
                    "line": 6,
                    "desc": "第 3 阶 = 1 + 2 = 3，滚动更新 prev2=2, prev1=3",
                },
                {
                    "items": [1, 2, 3, 5, "?"],
                    "pointers": {"prev2": 2, "prev1": 3},
                    "highlight": [3],
                    "done": [0, 1, 2, 3],
                    "vars": {"step": 4, "prev2": 3, "prev1": 5},
                    "line": 6,
                    "desc": "第 4 阶 = 2 + 3 = 5，滚动更新 prev2=3, prev1=5",
                },
                {
                    "items": [1, 2, 3, 5, 8],
                    "pointers": {"prev2": 3, "prev1": 4},
                    "highlight": [4],
                    "done": [0, 1, 2, 3, 4],
                    "vars": {"step": 5, "ans": 8},
                    "line": 7,
                    "desc": "第 5 阶 = 3 + 5 = 8，循环结束返回 8",
                },
            ],
        },
    },
    "W07-118 杨辉三角": {
        "lc": "LC 118",
        "title": "杨辉三角",
        "difficulty": "简单",
        "pattern": "逐行递推 DP",
        "intuition": "第 r 行长度为 r+1，首尾固定为 1，中间每个位置 j 等于上一行左肩 prev[j-1] 与右肩 prev[j] 之和。",
        "complexity": {"time": "O(N^2)", "space": "O(1)（不含输出）"},
        "code": """\
def generate(num_rows: int) -> list[list[int]]:
    tri: list[list[int]] = []
    for r in range(num_rows):
        row = [1] * (r + 1)
        for j in range(1, r):
            row[j] = tri[r - 1][j - 1] + tri[r - 1][j]
        tri.append(row)
    return tri""",
        "lineNotes": [
            {"line": 4, "text": "预填全 1 数组，天然处理好每行首尾为 1 及前两行边界"},
            {"line": 5, "text": "仅填充严格内部下标 1..r-1，r=0 和 r=1 时自动跳过内循环"},
            {"line": 6, "text": "当前元素等于上一行相邻两元素之和"},
        ],
        "pitfalls": [
            "内层循环写成 range(1, r + 1) 会访问 tri[r-1][r] 导致 IndexError。",
            "若复用同一个 row 列表对象而不新建，tri 中所有行会指向同一份数据。",
        ],
        "anim": {
            "kind": "array_ptr",
            "title": "num_rows = 4 逐行构造杨辉三角",
            "steps": [
                {
                    "items": ["[1]"],
                    "pointers": {"r": 0},
                    "highlight": [0],
                    "done": [0],
                    "vars": {"r": 0},
                    "line": 7,
                    "desc": "r=0：生成第 1 行 [1]",
                },
                {
                    "items": ["[1]", "[1,1]"],
                    "pointers": {"r": 1},
                    "highlight": [1],
                    "done": [0, 1],
                    "vars": {"r": 1},
                    "line": 7,
                    "desc": "r=1：无内部元素，直接生成第 2 行 [1, 1]",
                },
                {
                    "items": ["[1]", "[1,1]", "[1,2,1]"],
                    "pointers": {"r": 2},
                    "highlight": [2],
                    "done": [0, 1, 2],
                    "vars": {"r": 2, "row[1]": "1+1=2"},
                    "line": 6,
                    "desc": "r=2：计算 row[1]=1+1=2，生成第 3 行 [1, 2, 1]",
                },
                {
                    "items": ["[1]", "[1,1]", "[1,2,1]", "[1,3,3,1]"],
                    "pointers": {"r": 3},
                    "highlight": [3],
                    "done": [0, 1, 2, 3],
                    "vars": {"r": 3, "row[1..2]": "3, 3"},
                    "line": 6,
                    "desc": "r=3：分别算得 1+2=3 和 2+1=3，生成第 4 行 [1, 3, 3, 1]",
                },
            ],
        },
    },
    "W07-198 打家劫舍": {
        "lc": "LC 198",
        "title": "打家劫舍",
        "difficulty": "中等",
        "pattern": "选或不选一维 DP",
        "intuition": "面对第 i 间房只有两个选择：不偷（沿用前 i-1 间最优 prev1）或偷（前 i-2 间最优 prev2 加上 nums[i]），取较大值滚动更新。",
        "complexity": {"time": "O(N)", "space": "O(1)"},
        "code": """\
def rob(nums: list[int]) -> int:
    prev2 = 0
    prev1 = 0
    for x in nums:
        cur = max(prev1, prev2 + x)
        prev2, prev1 = prev1, cur
    return prev1""",
        "lineNotes": [
            {"line": 2, "text": "prev2、prev1 均初始化为 0，自然兼容空数组和单元素数组"},
            {"line": 5, "text": "状态转移：不偷当前房 prev1 vs 偷当前房 prev2 + x"},
            {"line": 6, "text": "滚动推进两个状态变量，空间压缩到 O(1)"},
        ],
        "pitfalls": [
            "误以为只能隔一间偷一间（奇偶下标分别求和），反例 [2, 1, 1, 2] 最优解是选首尾 2+2=4。",
            "用数组写 dp 时未处理 len(nums) == 1，直接访问 dp[1] = max(nums[0], nums[1]) 会越界。",
        ],
        "anim": {
            "kind": "array_ptr",
            "title": "nums = [2, 7, 9, 3, 1] 滚动 DP",
            "steps": [
                {
                    "items": [2, 7, 9, 3, 1],
                    "pointers": {"i": 0},
                    "highlight": [0],
                    "done": [],
                    "auxTitle": "dp 状态",
                    "auxItems": [2],
                    "vars": {"prev2": 0, "prev1": 2},
                    "line": 5,
                    "desc": "x=2：max(0, 0+2) = 2，偷第 0 间",
                },
                {
                    "items": [2, 7, 9, 3, 1],
                    "pointers": {"i": 1},
                    "highlight": [1],
                    "done": [0],
                    "auxTitle": "dp 状态",
                    "auxItems": [2, 7],
                    "vars": {"prev2": 2, "prev1": 7},
                    "line": 5,
                    "desc": "x=7：max(2, 0+7) = 7，改偷第 1 间更优",
                },
                {
                    "items": [2, 7, 9, 3, 1],
                    "pointers": {"i": 2},
                    "highlight": [2],
                    "done": [0, 1],
                    "auxTitle": "dp 状态",
                    "auxItems": [2, 7, 11],
                    "vars": {"prev2": 7, "prev1": 11},
                    "line": 5,
                    "desc": "x=9：max(7, 2+9) = 11，偷第 0+2 间",
                },
                {
                    "items": [2, 7, 9, 3, 1],
                    "pointers": {"i": 3},
                    "highlight": [3],
                    "done": [0, 1, 2],
                    "auxTitle": "dp 状态",
                    "auxItems": [2, 7, 11, 11],
                    "vars": {"prev2": 11, "prev1": 11},
                    "line": 5,
                    "desc": "x=3：max(11, 7+3) = 11，不偷第 3 间",
                },
                {
                    "items": [2, 7, 9, 3, 1],
                    "pointers": {"i": 4},
                    "highlight": [4],
                    "done": [0, 1, 2, 3, 4],
                    "auxTitle": "dp 状态",
                    "auxItems": [2, 7, 11, 11, 12],
                    "vars": {"prev2": 11, "prev1": 12},
                    "line": 7,
                    "desc": "x=1：max(11, 11+1) = 12，返回最大金额 12",
                },
            ],
        },
    },
    "W07-53 最大子数组和": {
        "lc": "LC 53",
        "title": "最大子数组和",
        "difficulty": "中等",
        "pattern": "Kadane 算法（以 i 结尾的最大和）",
        "intuition": "设 cur 为必须以当前元素结尾的最大子数组和：如果前一段 cur <= 0，带上它只会拖后腿，直接另起炉灶从 x 重新累加。",
        "complexity": {"time": "O(N)", "space": "O(1)"},
        "code": """\
def max_sub_array(nums: list[int]) -> int:
    cur = best = nums[0]
    for x in nums[1:]:
        cur = max(x, cur + x)
        if cur > best:
            best = cur
    return best""",
        "lineNotes": [
            {"line": 2, "text": "用 nums[0] 初始化 cur 和 best，保证全负数数组返回最大负数"},
            {"line": 4, "text": "核心决策：接在旧子数组后面 cur + x，还是从 x 另起一段"},
            {"line": 5, "text": "每次更新以当前位置结尾的最优解后，同步刷新全局最大值 best"},
        ],
        "pitfalls": [
            "把 best 初始化为 0，在全负数输入 [-3, -2, -5] 时会错误返回 0 而非 -2。",
            "忘记题目要求非空连续子数组，遇到负数就直接把 best 也重置了。",
        ],
        "anim": {
            "kind": "array_ptr",
            "title": "nums = [-2, 1, -3, 4, -1, 2] Kadane 扫描",
            "steps": [
                {
                    "items": [-2, 1, -3, 4, -1, 2],
                    "pointers": {"i": 0},
                    "highlight": [0],
                    "done": [],
                    "window": [0, 0],
                    "vars": {"cur": -2, "best": -2},
                    "line": 2,
                    "desc": "初始化 cur=-2, best=-2",
                },
                {
                    "items": [-2, 1, -3, 4, -1, 2],
                    "pointers": {"i": 1},
                    "highlight": [1],
                    "done": [0],
                    "window": [1, 1],
                    "vars": {"cur": 1, "best": 1},
                    "line": 4,
                    "desc": "x=1：-2+1=-1 < 1，抛弃前面负贡献另起一段，cur=1, best=1",
                },
                {
                    "items": [-2, 1, -3, 4, -1, 2],
                    "pointers": {"i": 3},
                    "highlight": [3],
                    "done": [0, 1, 2],
                    "window": [3, 3],
                    "vars": {"cur": 4, "best": 4},
                    "line": 6,
                    "desc": "经 -3 得 cur=-2 后，到 x=4 另起炉灶，cur=4 刷新 best=4",
                },
                {
                    "items": [-2, 1, -3, 4, -1, 2],
                    "pointers": {"i": 4},
                    "highlight": [4],
                    "done": [0, 1, 2, 3],
                    "window": [3, 4],
                    "vars": {"cur": 3, "best": 4},
                    "line": 4,
                    "desc": "x=-1：cur=4+(-1)=3 仍为正，保留该子数组继续向右延展",
                },
                {
                    "items": [-2, 1, -3, 4, -1, 2],
                    "pointers": {"i": 5},
                    "highlight": [5],
                    "done": [0, 1, 2, 3, 4, 5],
                    "window": [3, 5],
                    "vars": {"cur": 5, "best": 5},
                    "line": 7,
                    "desc": "x=2：cur=3+2=5 刷新 best=5，最优区间 [4, -1, 2]",
                },
            ],
        },
    },
    "W07-322 零钱兑换": {
        "lc": "LC 322",
        "title": "零钱兑换",
        "difficulty": "中等",
        "pattern": "完全背包求最小硬币数",
        "intuition": "设 dp[a] 为凑出金额 a 所需最少硬币数：每枚举一枚硬币 c，就从 c 到 amount 正序松弛 dp[a] = min(dp[a], dp[a-c] + 1)，正序表示同一硬币可无限复用。",
        "complexity": {"time": "O(amount * len(coins))", "space": "O(amount)"},
        "code": """\
def coin_change(coins: list[int], amount: int) -> int:
    inf = amount + 1
    dp = [inf] * (amount + 1)
    dp[0] = 0
    for c in coins:
        for a in range(c, amount + 1):
            if dp[a - c] + 1 < dp[a]:
                dp[a] = dp[a - c] + 1
    return -1 if dp[amount] == inf else dp[amount]""",
        "lineNotes": [
            {"line": 2, "text": "用 amount + 1 充当不可达哨兵，避免 float('inf') 类型转换"},
            {"line": 4, "text": "凑出金额 0 需要 0 枚硬币，是所有状态转移的起点"},
            {"line": 6, "text": "正序遍历金额 a，使 dp[a - c] 可包含多枚当前硬币 c（完全背包）"},
            {"line": 9, "text": "若 dp[amount] 仍为哨兵值，说明无解返回 -1"},
        ],
        "pitfalls": [
            "贪心每次优先拿最大面值硬币是错的，反例 coins=[1, 3, 4], amount=6：贪心 4+1+1=3 枚，最优 3+3=2 枚。",
            "dp 长度误开成 amount 而非 amount + 1，或者忘记对 amount == 0 返回 0。",
        ],
        "anim": {
            "kind": "array_ptr",
            "title": "coins = [1, 2, 5], amount = 5 完全背包",
            "steps": [
                {
                    "items": [0, "∞", "∞", "∞", "∞", "∞"],
                    "pointers": {"a": 0},
                    "highlight": [0],
                    "done": [0],
                    "vars": {"coin": "-", "dp[0]": 0},
                    "line": 4,
                    "desc": "初始化 dp[0]=0，其余金额设为哨兵 ∞(6)",
                },
                {
                    "items": [0, 1, 2, 3, 4, 5],
                    "pointers": {"a": 5},
                    "highlight": [1, 2, 3, 4, 5],
                    "done": [0],
                    "vars": {"coin": 1},
                    "line": 8,
                    "desc": "枚举硬币 c=1 正序更新，dp 变为全用 1 元的枚数 [0,1,2,3,4,5]",
                },
                {
                    "items": [0, 1, 1, 2, 2, 3],
                    "pointers": {"a": 4},
                    "highlight": [2, 3, 4, 5],
                    "done": [0, 1],
                    "vars": {"coin": 2, "dp[4]": "dp[2]+1=2"},
                    "line": 8,
                    "desc": "枚举硬币 c=2：dp[2]=1, dp[3]=2, dp[4]=2, dp[5]=3",
                },
                {
                    "items": [0, 1, 1, 2, 2, 1],
                    "pointers": {"a": 5},
                    "highlight": [5],
                    "done": [0, 1, 2, 3, 4, 5],
                    "vars": {"coin": 5, "dp[5]": "min(3, dp[0]+1)=1"},
                    "line": 9,
                    "desc": "枚举硬币 c=5：dp[5] 松弛为 dp[0]+1=1，最终返回 1",
                },
            ],
        },
    },
    "W07-300 最长递增子序列": {
        "lc": "LC 300",
        "title": "最长递增子序列",
        "difficulty": "中等",
        "pattern": "贪心 + 二分查找（Patience Sorting）",
        "intuition": "维护单调递增数组 tails，其中 tails[k] 表示长度为 k+1 的递增子序列能拥有的最小末尾值；对每个 x 二分找首个 >= x 的位置替换，把末尾压得越低后续越容易接长。",
        "complexity": {"time": "O(N log N)", "space": "O(N)"},
        "code": """\
from bisect import bisect_left

def length_of_lis(nums: list[int]) -> int:
    tails: list[int] = []
    for x in nums:
        idx = bisect_left(tails, x)
        if idx == len(tails):
            tails.append(x)
        else:
            tails[idx] = x
    return len(tails)""",
        "lineNotes": [
            {"line": 4, "text": "tails 始终保持严格递增，长度即为当前 LIS 长度"},
            {"line": 6, "text": "bisect_left 找首个 >= x 的位置（保证严格递增；非降则换 bisect_right）"},
            {"line": 8, "text": "x 大于所有末尾值时直接追加，LIS 长度 +1"},
            {"line": 10, "text": "否则原地替换掉更大的末尾值，为后续元素留出更大上升空间"},
        ],
        "pitfalls": [
            "误把 tails 本身当成真实的 LIS 序列输出：替换操作可能把后面的小值换到前面，tails 仅保证长度正确。",
            "用 bisect_right 代替 bisect_left 会把相等元素算作递增，违背题目“严格递增”要求。",
        ],
        "anim": {
            "kind": "array_ptr",
            "title": "nums = [10, 9, 2, 5, 3, 7] 维护 tails",
            "steps": [
                {
                    "items": [10, 9, 2, 5, 3, 7],
                    "pointers": {"i": 0},
                    "highlight": [0],
                    "done": [],
                    "auxTitle": "tails 数组",
                    "auxItems": [10],
                    "vars": {"x": 10, "idx": 0},
                    "line": 8,
                    "desc": "x=10：tails 为空直接追加，tails=[10]",
                },
                {
                    "items": [10, 9, 2, 5, 3, 7],
                    "pointers": {"i": 2},
                    "highlight": [1, 2],
                    "done": [0, 1],
                    "auxTitle": "tails 数组",
                    "auxItems": [2],
                    "vars": {"x": 2, "idx": 0},
                    "line": 10,
                    "desc": "x=9、x=2 依次替换 tails[0]，把长度 1 的最小末尾压到 2",
                },
                {
                    "items": [10, 9, 2, 5, 3, 7],
                    "pointers": {"i": 3},
                    "highlight": [3],
                    "done": [0, 1, 2],
                    "auxTitle": "tails 数组",
                    "auxItems": [2, 5],
                    "vars": {"x": 5, "idx": 1},
                    "line": 8,
                    "desc": "x=5 > 2，追加到末尾，tails=[2, 5]",
                },
                {
                    "items": [10, 9, 2, 5, 3, 7],
                    "pointers": {"i": 4},
                    "highlight": [4],
                    "done": [0, 1, 2, 3],
                    "auxTitle": "tails 数组",
                    "auxItems": [2, 3],
                    "vars": {"x": 3, "idx": 1},
                    "line": 10,
                    "desc": "x=3 二分命中 idx=1，用更优末尾 3 替换 5，tails=[2, 3]",
                },
                {
                    "items": [10, 9, 2, 5, 3, 7],
                    "pointers": {"i": 5},
                    "highlight": [5],
                    "done": [0, 1, 2, 3, 4, 5],
                    "auxTitle": "tails 数组",
                    "auxItems": [2, 3, 7],
                    "vars": {"x": 7, "ans": 3},
                    "line": 11,
                    "desc": "x=7 > 3 追加，最终 tails=[2, 3, 7]，返回 LIS 长度 3",
                },
            ],
        },
    },
    # =========================================================================
    # W08: 背包 DP & 二维/区间 DP (10 items)
    # =========================================================================
    "W08-139 单词拆分": {
        "lc": "LC 139",
        "title": "单词拆分",
        "difficulty": "中等",
        "pattern": "前缀切分 DP（有序完全背包）",
        "intuition": "设 dp[i] 表示前 i 个字符能否由词典拼出：枚举切分点 j，只要 dp[j] 为真且后缀 s[j:i] 在词典集合中，dp[i] 即可置为 True。",
        "complexity": {"time": "O(N^2)", "space": "O(N + M)"},
        "code": """\
def word_break(s: str, word_dict: list[str]) -> bool:
    words = set(word_dict)
    max_len = max((len(w) for w in words), default=0)
    n = len(s)
    dp = [False] * (n + 1)
    dp[0] = True
    for i in range(1, n + 1):
        for j in range(max(0, i - max_len), i):
            if dp[j] and s[j:i] in words:
                dp[i] = True
                break
    return dp[n]""",
        "lineNotes": [
            {"line": 2, "text": "转成 set 保证子串查表平均 O(1)，并用 max_len 限制回看窗口"},
            {"line": 6, "text": "空前缀 dp[0]=True 作为递推起点"},
            {"line": 8, "text": "外层枚举前缀长度 i，内层只回看最长单词长度范围内的切分点 j"},
            {"line": 10, "text": "找到任一合法切分即立刻 break，避免多余切片"},
        ],
        "pitfalls": [
            "外层先遍历 wordDict、内层遍历 i 会把顺序固定死，错把排列切分当成组合背包。",
            "未将 word_dict 转为 set，每次 s[j:i] in word_dict 线性查找会拖慢到 O(N^2 * M)。",
        ],
        "anim": {
            "kind": "array_ptr",
            "title": 's = "leetcode", dict = ["leet", "code"]',
            "steps": [
                {
                    "items": ["T", "F", "F", "F", "F", "F", "F", "F", "F"],
                    "pointers": {"i": 0},
                    "highlight": [0],
                    "done": [0],
                    "vars": {"dp[0]": True},
                    "line": 6,
                    "desc": "初始化 dp[0]=True，其余位置为 False",
                },
                {
                    "items": ["T", "F", "F", "F", "F", "F", "F", "F", "F"],
                    "pointers": {"j": 0, "i": 3},
                    "highlight": [1, 2, 3],
                    "done": [0],
                    "window": [0, 3],
                    "vars": {"sub": "lee", "in_dict": False},
                    "line": 9,
                    "desc": "i=1..3 时 'l'/'le'/'lee' 均不在词典，dp[1..3] 保持 False",
                },
                {
                    "items": ["T", "F", "F", "F", "T", "F", "F", "F", "F"],
                    "pointers": {"j": 0, "i": 4},
                    "highlight": [4],
                    "done": [0, 4],
                    "window": [0, 4],
                    "vars": {"sub": "leet", "dp[4]": True},
                    "line": 10,
                    "desc": "i=4, j=0：dp[0]=True 且 'leet' 在词典中，置 dp[4]=True",
                },
                {
                    "items": ["T", "F", "F", "F", "T", "F", "F", "F", "T"],
                    "pointers": {"j": 4, "i": 8},
                    "highlight": [8],
                    "done": [0, 4, 8],
                    "window": [4, 8],
                    "vars": {"sub": "code", "dp[8]": True},
                    "line": 12,
                    "desc": "i=8, j=4：dp[4]=True 且 'code' 命中词典，dp[8]=True 返回 True",
                },
            ],
        },
    },
    "W08-416 分割等和子集": {
        "lc": "LC 416",
        "title": "分割等和子集",
        "difficulty": "中等",
        "pattern": "0-1 背包可行性 DP（逆序滚动）",
        "intuition": "总和为奇数必然无解；否则等价于从数组选若干数恰好装满容量 target = total // 2 的 0-1 背包，内层必须逆序更新以保证每个数最多选一次。",
        "complexity": {"time": "O(N * target)", "space": "O(target)"},
        "code": """\
def can_partition(nums: list[int]) -> bool:
    total = sum(nums)
    if total % 2 == 1:
        return False
    target = total // 2
    dp = [False] * (target + 1)
    dp[0] = True
    for x in nums:
        for s in range(target, x - 1, -1):
            if dp[s - x]:
                dp[s] = True
        if dp[target]:
            return True
    return dp[target]""",
        "lineNotes": [
            {"line": 3, "text": "总和为奇数时无法平分成两个整数子集，直接剪枝返回 False"},
            {"line": 7, "text": "dp[0]=True 表示不选任何数可凑出和为 0"},
            {"line": 9, "text": "逆序遍历容量 s，防止同一元素 x 在本轮被重复计入"},
            {"line": 12, "text": "一旦凑出 target 立即提前返回 True"},
        ],
        "pitfalls": [
            "内层写成正序 range(x, target + 1) 会退化成完全背包，把同一个元素重复选多次导致误判 True。",
            "未检查数组最大值是否已超过 target 或总和为奇数，浪费算力或引入越界。",
        ],
        "anim": {
            "kind": "array_ptr",
            "title": "nums = [1, 2, 3, 2], target = 4 逆序 0-1 背包",
            "steps": [
                {
                    "items": ["T", "F", "F", "F", "F"],
                    "pointers": {"s": 0},
                    "highlight": [0],
                    "done": [0],
                    "vars": {"x": "-", "target": 4},
                    "line": 7,
                    "desc": "total=8, target=4，初始化 dp=[T, F, F, F, F]",
                },
                {
                    "items": ["T", "T", "F", "F", "F"],
                    "pointers": {"s": 1},
                    "highlight": [1],
                    "done": [0, 1],
                    "vars": {"x": 1, "s": "4->1"},
                    "line": 11,
                    "desc": "处理 x=1 逆序扫描：dp[1] |= dp[0]，凑出和 {0, 1}",
                },
                {
                    "items": ["T", "T", "T", "T", "F"],
                    "pointers": {"s": 3},
                    "highlight": [2, 3],
                    "done": [0, 1, 2, 3],
                    "vars": {"x": 2, "s": "4->2"},
                    "line": 11,
                    "desc": "处理 x=2 逆序扫描：dp[3]|=dp[1]、dp[2]|=dp[0]，凑出 {0,1,2,3}",
                },
                {
                    "items": ["T", "T", "T", "T", "T"],
                    "pointers": {"s": 4},
                    "highlight": [4],
                    "done": [0, 1, 2, 3, 4],
                    "vars": {"x": 3, "dp[4]": "dp[1]=T"},
                    "line": 13,
                    "desc": "处理 x=3：dp[4] |= dp[4-3]=True，命中 target=4 提前返回 True",
                },
            ],
        },
    },
    "W08-152 乘积最大子数组": {
        "lc": "LC 152",
        "title": "乘积最大子数组",
        "difficulty": "中等",
        "pattern": "双状态 DP（同时维护最大/最小乘积）",
        "intuition": "负数会把最小值翻身成最大值，所以每个位置必须同时维护以当前元素结尾的最大乘积 hi 和最小乘积 lo，遇负数先互换两者再乘 x。",
        "complexity": {"time": "O(N)", "space": "O(1)"},
        "code": """\
def max_product(nums: list[int]) -> int:
    hi = lo = best = nums[0]
    for x in nums[1:]:
        if x < 0:
            hi, lo = lo, hi
        hi = max(x, hi * x)
        lo = min(x, lo * x)
        if hi > best:
            best = hi
    return best""",
        "lineNotes": [
            {"line": 2, "text": "以 nums[0] 初始化最大/最小乘积与全局答案，兼容单元素负数"},
            {"line": 4, "text": "遇到负数时，原本最小乘积乘完变最大、原本最大变最小，先交换"},
            {"line": 6, "text": "对比从 x 重开还是接在前面，自然处理遇到 0 后重启的情况"},
            {"line": 8, "text": "每步刷新全局最优乘积 best"},
        ],
        "pitfalls": [
            "只维护最大值 hi 而不维护最小值 lo，会在 [-2, 3, -4] 上漏掉 (-2)*3*(-4)=24。",
            "未同时更新 hi 和 lo（在修改完 hi 后用新 hi 去算 lo）会造成状态污染。",
        ],
        "anim": {
            "kind": "array_ptr",
            "title": "nums = [2, 3, -2, 4, -1] 同步维护 hi / lo",
            "steps": [
                {
                    "items": [2, 3, -2, 4, -1],
                    "pointers": {"i": 0},
                    "highlight": [0],
                    "done": [0],
                    "vars": {"hi": 2, "lo": 2, "best": 2},
                    "line": 2,
                    "desc": "初始化 hi=2, lo=2, best=2",
                },
                {
                    "items": [2, 3, -2, 4, -1],
                    "pointers": {"i": 1},
                    "highlight": [1],
                    "done": [0, 1],
                    "window": [0, 1],
                    "vars": {"hi": 6, "lo": 3, "best": 6},
                    "line": 9,
                    "desc": "x=3：hi=6, lo=3，刷新 best=6",
                },
                {
                    "items": [2, 3, -2, 4, -1],
                    "pointers": {"i": 2},
                    "highlight": [2],
                    "done": [0, 1, 2],
                    "window": [0, 2],
                    "vars": {"hi": -2, "lo": -12, "best": 6},
                    "line": 5,
                    "desc": "x=-2<0 交换 hi/lo 后相乘：hi=-2, lo=-12，保留负最小值待翻盘",
                },
                {
                    "items": [2, 3, -2, 4, -1],
                    "pointers": {"i": 3},
                    "highlight": [3],
                    "done": [0, 1, 2, 3],
                    "window": [0, 3],
                    "vars": {"hi": 4, "lo": -48, "best": 6},
                    "line": 7,
                    "desc": "x=4：hi=max(4,-8)=4, lo=-12*4=-48",
                },
                {
                    "items": [2, 3, -2, 4, -1],
                    "pointers": {"i": 4},
                    "highlight": [4],
                    "done": [0, 1, 2, 3, 4],
                    "window": [0, 4],
                    "vars": {"hi": 48, "lo": -4, "best": 48},
                    "line": 10,
                    "desc": "x=-1<0 交换后 lo=-48 翻身为 hi=48，刷新全局最优返回 48",
                },
            ],
        },
    },
    "W08-279 完全平方数": {
        "lc": "LC 279",
        "title": "完全平方数",
        "difficulty": "中等",
        "pattern": "完全背包求最少个数",
        "intuition": "把 1, 4, 9, ... 看作无限供应的硬币，dp[i] 表示和为 i 的最少完全平方数个数；对每个 i 枚举满足 j*j <= i 的平方数转移 dp[i] = min(dp[i], dp[i - j*j] + 1)。",
        "complexity": {"time": "O(N * sqrt(N))", "space": "O(N)"},
        "code": """\
def num_squares(n: int) -> int:
    dp = [0] + [n] * n
    for i in range(1, n + 1):
        j = 1
        while j * j <= i:
            cand = dp[i - j * j] + 1
            if cand < dp[i]:
                dp[i] = cand
            j += 1
    return dp[n]""",
        "lineNotes": [
            {"line": 2, "text": "dp[0]=0，其余初始化为上界 n（全用 1 拼出最多 n 个）"},
            {"line": 5, "text": "只枚举不超过当前目标 i 的完全平方数 j*j"},
            {"line": 6, "text": "选一个 j*j 后，剩余部分直接复用已算好的最优解 dp[i - j*j]"},
            {"line": 10, "text": "返回和为 n 的最少完全平方数个数"},
        ],
        "pitfalls": [
            "贪心每次减去最大完全平方数是错的，反例 n=12：贪心 9+1+1+1=4 个，最优 4+4+4=3 个。",
            "内层条件误写成 j * j < i 漏掉恰好是完全平方数本身（如 4、9）应为 1 的情况。",
        ],
        "anim": {
            "kind": "array_ptr",
            "title": "n = 5 完全平方数 DP（可用平方数 1, 4）",
            "steps": [
                {
                    "items": [0, 5, 5, 5, 5, 5],
                    "pointers": {"i": 0},
                    "highlight": [0],
                    "done": [0],
                    "vars": {"dp[0]": 0},
                    "line": 2,
                    "desc": "初始化 dp[0]=0，dp[1..5]=5",
                },
                {
                    "items": [0, 1, 2, 3, 5, 5],
                    "pointers": {"i": 3},
                    "highlight": [1, 2, 3],
                    "done": [0, 1, 2, 3],
                    "vars": {"i": "1..3", "sq": 1},
                    "line": 8,
                    "desc": "i=1..3 只能选平方数 1，依次得出 dp[1]=1, dp[2]=2, dp[3]=3",
                },
                {
                    "items": [0, 1, 2, 3, 1, 5],
                    "pointers": {"i": 4},
                    "highlight": [4],
                    "done": [0, 1, 2, 3, 4],
                    "vars": {"i": 4, "j": 2, "dp[4]": "dp[0]+1=1"},
                    "line": 8,
                    "desc": "i=4：j=1 得 4，j=2 选平方数 4 得 dp[4-4]+1=1",
                },
                {
                    "items": [0, 1, 2, 3, 1, 2],
                    "pointers": {"i": 5},
                    "highlight": [5],
                    "done": [0, 1, 2, 3, 4, 5],
                    "vars": {"i": 5, "dp[5]": "min(dp[4]+1, dp[1]+1)=2"},
                    "line": 10,
                    "desc": "i=5：选 1 或 4 均可得到 2（4+1），返回 2",
                },
            ],
        },
    },
    "W08-62 不同路径": {
        "lc": "LC 62",
        "title": "不同路径",
        "difficulty": "中等",
        "pattern": "二维网格路径计数 DP",
        "intuition": "机器人只能向右或向下，第一行和第一列都只有 1 条直线路径，其余每个格子 (r, c) 的路径数等于上方与左方格子路径数之和。",
        "complexity": {"time": "O(M * N)", "space": "O(M * N)（可滚成 O(N)）"},
        "code": """\
def unique_paths(m: int, n: int) -> int:
    dp = [[1] * n for _ in range(m)]
    for r in range(1, m):
        for c in range(1, n):
            dp[r][c] = dp[r - 1][c] + dp[r][c - 1]
    return dp[m - 1][n - 1]""",
        "lineNotes": [
            {"line": 2, "text": "全表初始化为 1，一步搞定第 0 行和第 0 列的边界条件"},
            {"line": 3, "text": "从 (1, 1) 开始逐行逐列填表，依赖格必然已经算好"},
            {"line": 5, "text": "状态转移：到达 (r, c) 的走法 = 从上方下来 + 从左方过来"},
        ],
        "pitfalls": [
            "用 [[1] * n] * m 创建二维表会让所有行共享同一引用，修改一行导致整列全错。",
            "组合数学公式 C(m+n-2, m-1) 虽能 O(min(m,n)) 求解，但面试中容易算错 m+n-2 的减 2。",
        ],
        "anim": {
            "kind": "dp_grid",
            "title": "m = 3, n = 3 网格路径计数",
            "steps": [
                {
                    "rows": ["r0", "r1", "r2"],
                    "cols": ["c0", "c1", "c2"],
                    "grid": [[1, 1, 1], [1, 0, 0], [1, 0, 0]],
                    "activeCell": [0, 0],
                    "fromCells": [],
                    "vars": {"init": "首行首列全为 1"},
                    "line": 2,
                    "desc": "边界初始化：第 0 行与第 0 列所有格子均只有 1 条路径",
                },
                {
                    "rows": ["r0", "r1", "r2"],
                    "cols": ["c0", "c1", "c2"],
                    "grid": [[1, 1, 1], [1, 2, 0], [1, 0, 0]],
                    "activeCell": [1, 1],
                    "fromCells": [[0, 1], [1, 0]],
                    "vars": {"dp[1][1]": "1 + 1 = 2"},
                    "line": 5,
                    "desc": "计算 (1,1)：上方 1 + 左方 1 = 2",
                },
                {
                    "rows": ["r0", "r1", "r2"],
                    "cols": ["c0", "c1", "c2"],
                    "grid": [[1, 1, 1], [1, 2, 3], [1, 3, 0]],
                    "activeCell": [2, 1],
                    "fromCells": [[1, 1], [2, 0]],
                    "vars": {"dp[1][2]": 3, "dp[2][1]": 3},
                    "line": 5,
                    "desc": "依次填出 (1,2)=1+2=3 与 (2,1)=2+1=3",
                },
                {
                    "rows": ["r0", "r1", "r2"],
                    "cols": ["c0", "c1", "c2"],
                    "grid": [[1, 1, 1], [1, 2, 3], [1, 3, 6]],
                    "activeCell": [2, 2],
                    "fromCells": [[1, 2], [2, 1]],
                    "vars": {"ans": 6},
                    "line": 6,
                    "desc": "终点 (2,2) = 3 + 3 = 6，共有 6 条不同路径",
                },
            ],
        },
    },
    "W08-64 最小路径和": {
        "lc": "LC 64",
        "title": "最小路径和",
        "difficulty": "中等",
        "pattern": "二维网格最值 DP",
        "intuition": "每个格子的最小累计代价等于当前格子权重加上上方与左方到达代价的较小值；首行只能一路累加左边，首列只能一路累加上边。",
        "complexity": {"time": "O(M * N)", "space": "O(M * N)（可原地 O(1)）"},
        "code": """\
def min_path_sum(grid: list[list[int]]) -> int:
    m, n = len(grid), len(grid[0])
    dp = [[0] * n for _ in range(m)]
    dp[0][0] = grid[0][0]
    for c in range(1, n):
        dp[0][c] = dp[0][c - 1] + grid[0][c]
    for r in range(1, m):
        dp[r][0] = dp[r - 1][0] + grid[r][0]
    for r in range(1, m):
        for c in range(1, n):
            dp[r][c] = min(dp[r - 1][c], dp[r][c - 1]) + grid[r][c]
    return dp[m - 1][n - 1]""",
        "lineNotes": [
            {"line": 4, "text": "起点 (0, 0) 代价就是自身权重 grid[0][0]"},
            {"line": 5, "text": "首行只能向右走，逐格求前缀和"},
            {"line": 7, "text": "首列只能向下走，逐格求前缀和"},
            {"line": 11, "text": "内部格子从上/左选更小代价，再加上当前格子权重"},
        ],
        "pitfalls": [
            "直接修改输入 grid 虽然省空间，但面试时应先询问面试官是否允许破坏原矩阵。",
            "用 1-indexed 哨兵表时忘记把 dp[0][1] 或 dp[1][0] 设为 0、其余边界设为 inf，导致起点转移出错。",
        ],
        "anim": {
            "kind": "dp_grid",
            "title": "grid = [[1,3,1],[1,5,1],[4,2,1]] 最小路径和",
            "steps": [
                {
                    "rows": ["r0", "r1", "r2"],
                    "cols": ["c0", "c1", "c2"],
                    "grid": [[1, 4, 5], [2, 0, 0], [6, 0, 0]],
                    "activeCell": [0, 2],
                    "fromCells": [[0, 1]],
                    "vars": {"row0": "[1,4,5]", "col0": "[1,2,6]"},
                    "line": 8,
                    "desc": "先累加首行 [1,4,5] 与首列 [1,2,6] 的唯一路径代价",
                },
                {
                    "rows": ["r0", "r1", "r2"],
                    "cols": ["c0", "c1", "c2"],
                    "grid": [[1, 4, 5], [2, 7, 0], [6, 0, 0]],
                    "activeCell": [1, 1],
                    "fromCells": [[0, 1], [1, 0]],
                    "vars": {"dp[1][1]": "min(4, 2) + 5 = 7"},
                    "line": 11,
                    "desc": "(1,1) 从左方 2 进入更省，7 = min(4, 2) + 5",
                },
                {
                    "rows": ["r0", "r1", "r2"],
                    "cols": ["c0", "c1", "c2"],
                    "grid": [[1, 4, 5], [2, 7, 6], [6, 8, 0]],
                    "activeCell": [1, 2],
                    "fromCells": [[0, 2], [1, 1]],
                    "vars": {"dp[1][2]": "min(5,7)+1=6", "dp[2][1]": "min(7,6)+2=8"},
                    "line": 11,
                    "desc": "填出 (1,2)=5+1=6 与 (2,1)=6+2=8",
                },
                {
                    "rows": ["r0", "r1", "r2"],
                    "cols": ["c0", "c1", "c2"],
                    "grid": [[1, 4, 5], [2, 7, 6], [6, 8, 7]],
                    "activeCell": [2, 2],
                    "fromCells": [[1, 2], [2, 1]],
                    "vars": {"ans": 7},
                    "line": 12,
                    "desc": "终点 (2,2) = min(6, 8) + 1 = 7，最优路径 1->3->1->1->1",
                },
            ],
        },
    },
    "W08-1143 最长公共子序列": {
        "lc": "LC 1143",
        "title": "最长公共子序列",
        "difficulty": "中等",
        "pattern": "双序列二维 DP",
        "intuition": "dp[i][j] 表示 text1 前 i 个字符与 text2 前 j 个字符的 LCS 长度：末位字符相等就沿对角线 +1，否则丢弃其中一个末位取上/左较大值。",
        "complexity": {"time": "O(M * N)", "space": "O(M * N)"},
        "code": """\
def longest_common_subsequence(text1: str, text2: str) -> int:
    m, n = len(text1), len(text2)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if text1[i - 1] == text2[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
    return dp[m][n]""",
        "lineNotes": [
            {"line": 3, "text": "开 (m+1) x (n+1) 哨兵表，第 0 行/列天然表示空串 LCS 为 0"},
            {"line": 6, "text": "注意字符串是 0-indexed，dp 下标 i, j 对应 text1[i-1], text2[j-1]"},
            {"line": 7, "text": "两字符匹配成功：直接接在左上角子问题后面长度 +1"},
            {"line": 9, "text": "不匹配时分别尝试跳过 text1[i-1] 或 text2[j-1]，取较大值"},
        ],
        "pitfalls": [
            "下标偏移写错：写成 text1[i] == text2[j] 会触发 IndexError 或错位比较。",
            "混淆“子序列”（可不连续）和“子串”（必须连续，不相等时要清零而非取 max）。",
        ],
        "anim": {
            "kind": "dp_grid",
            "title": 'text1 = "abc", text2 = "ac" 双序列 DP',
            "steps": [
                {
                    "rows": ["∅", "a", "b", "c"],
                    "cols": ["∅", "a", "c"],
                    "grid": [[0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0]],
                    "activeCell": [0, 0],
                    "fromCells": [],
                    "vars": {"init": "哨兵行/列全为 0"},
                    "line": 3,
                    "desc": "建立 4x3 的 DP 表，空串与任何串的 LCS 均为 0",
                },
                {
                    "rows": ["∅", "a", "b", "c"],
                    "cols": ["∅", "a", "c"],
                    "grid": [[0, 0, 0], [0, 1, 1], [0, 0, 0], [0, 0, 0]],
                    "activeCell": [1, 1],
                    "fromCells": [[0, 0]],
                    "vars": {"cmp": "'a'=='a'", "dp[1][1]": 1},
                    "line": 7,
                    "desc": "i=1('a'), j=1('a') 相等，沿左上角 +1 得 1；(1,2) 不等取 max(0,1)=1",
                },
                {
                    "rows": ["∅", "a", "b", "c"],
                    "cols": ["∅", "a", "c"],
                    "grid": [[0, 0, 0], [0, 1, 1], [0, 1, 1], [0, 0, 0]],
                    "activeCell": [2, 2],
                    "fromCells": [[1, 2], [2, 1]],
                    "vars": {"cmp": "'b'!='c'", "dp[2][2]": 1},
                    "line": 9,
                    "desc": "第 2 行字符 'b' 与 'a','c' 均不等，继承上方/左方最大值 1",
                },
                {
                    "rows": ["∅", "a", "b", "c"],
                    "cols": ["∅", "a", "c"],
                    "grid": [[0, 0, 0], [0, 1, 1], [0, 1, 1], [0, 1, 2]],
                    "activeCell": [3, 2],
                    "fromCells": [[2, 1]],
                    "vars": {"cmp": "'c'=='c'", "ans": 2},
                    "line": 10,
                    "desc": "(3,2) 命中 'c'=='c'，由左上角 dp[2][1]+1=2，返回 LCS 长度 2",
                },
            ],
        },
    },
    "W08-72 编辑距离": {
        "lc": "LC 72",
        "title": "编辑距离",
        "difficulty": "中等",
        "pattern": "双序列二维 DP（增删改三路转移）",
        "intuition": "dp[i][j] 表示把 word1 前 i 个字符改成 word2 前 j 个字符的最少步数：末位相同零代价继承左上角，否则从删除(上)、插入(左)、替换(左上)三者取最小再 +1。",
        "complexity": {"time": "O(M * N)", "space": "O(M * N)"},
        "code": """\
def min_distance(word1: str, word2: str) -> int:
    m, n = len(word1), len(word2)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(m + 1):
        dp[i][0] = i
    for j in range(n + 1):
        dp[0][j] = j
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if word1[i - 1] == word2[j - 1]:
                dp[i][j] = dp[i - 1][j - 1]
            else:
                dp[i][j] = 1 + min(
                    dp[i - 1][j],
                    dp[i][j - 1],
                    dp[i - 1][j - 1],
                )
    return dp[m][n]""",
        "lineNotes": [
            {"line": 4, "text": "首列 dp[i][0]=i 表示把前 i 个字符全部删除变成空串"},
            {"line": 6, "text": "首行 dp[0][j]=j 表示从空串连续插入 j 个字符"},
            {"line": 11, "text": "末位字符相同无需操作，直接沿左上角转移"},
            {"line": 13, "text": "三方向分别对应：上=删除 word1[i-1]，左=插入 word2[j-1]，左上=替换"},
        ],
        "pitfalls": [
            "忘记初始化第 0 行和第 0 列为 0, 1, 2, ...，把它们留在 0 会导致全表算错。",
            "字符相同时误写 +1，或者忘记处理 word1/word2 其中之一为空串的情况。",
        ],
        "anim": {
            "kind": "dp_grid",
            "title": 'word1 = "ab" -> word2 = "bc" 编辑距离',
            "steps": [
                {
                    "rows": ["∅", "a", "b"],
                    "cols": ["∅", "b", "c"],
                    "grid": [[0, 1, 2], [1, 0, 0], [2, 0, 0]],
                    "activeCell": [0, 0],
                    "fromCells": [],
                    "vars": {"base": "首行首列为步数 0,1,2"},
                    "line": 7,
                    "desc": "初始化边界：空串互转步数等于字符串长度",
                },
                {
                    "rows": ["∅", "a", "b"],
                    "cols": ["∅", "b", "c"],
                    "grid": [[0, 1, 2], [1, 1, 2], [2, 0, 0]],
                    "activeCell": [1, 1],
                    "fromCells": [[0, 1], [1, 0], [0, 0]],
                    "vars": {"'a'->'b'": "替换=1", "'a'->'bc'": 2},
                    "line": 13,
                    "desc": "(1,1) 'a'!='b' 取 1+min(1,1,0)=1（替换）；(1,2) 得 2",
                },
                {
                    "rows": ["∅", "a", "b"],
                    "cols": ["∅", "b", "c"],
                    "grid": [[0, 1, 2], [1, 1, 2], [2, 1, 0]],
                    "activeCell": [2, 1],
                    "fromCells": [[1, 0]],
                    "vars": {"'b'=='b'": "继承 dp[1][0]=1"},
                    "line": 11,
                    "desc": "(2,1) 末位 'b'=='b' 零代价继承左上角 dp[1][0]=1（删掉 'a'）",
                },
                {
                    "rows": ["∅", "a", "b"],
                    "cols": ["∅", "b", "c"],
                    "grid": [[0, 1, 2], [1, 1, 2], [2, 1, 2]],
                    "activeCell": [2, 2],
                    "fromCells": [[1, 2], [2, 1], [1, 1]],
                    "vars": {"ans": 2},
                    "line": 18,
                    "desc": "(2,2) 'b'!='c' 得 1+min(2,1,1)=2（删 'a' + 插 'c'），返回 2",
                },
            ],
        },
    },
    "W08-5 最长回文子串": {
        "lc": "LC 5",
        "title": "最长回文子串",
        "difficulty": "中等",
        "pattern": "区间二维 DP（也可中心扩展 O(1) 空间）",
        "intuition": "dp[i][j] 表示 s[i..j] 是否回文：当首尾 s[i]==s[j] 且长度 <= 3 或内部 dp[i+1][j-1] 为真时就是回文；按子串长度由短到长填表并记录最长起止位置。",
        "complexity": {"time": "O(N^2)", "space": "O(N^2)（中心扩展可降为 O(1)）"},
        "code": """\
def longest_palindrome(s: str) -> str:
    n = len(s)
    dp = [[False] * n for _ in range(n)]
    start, max_len = 0, 1
    for i in range(n - 1, -1, -1):
        for j in range(i, n):
            if s[i] == s[j] and (j - i <= 2 or dp[i + 1][j - 1]):
                dp[i][j] = True
                if j - i + 1 > max_len:
                    start, max_len = i, j - i + 1
    return s[start : start + max_len]""",
        "lineNotes": [
            {"line": 5, "text": "i 必须倒序遍历，确保计算 dp[i][j] 时左下角 dp[i+1][j-1] 已算完"},
            {"line": 7, "text": "j - i <= 2 涵盖长度 1、2、3（如 'a'、'aa'、'aba'），无需查内部格"},
            {"line": 9, "text": "发现更长回文区间时仅记录起点和长度，避免循环内频繁字符串切片"},
            {"line": 11, "text": "最后做一次切片返回最长回文子串"},
        ],
        "pitfalls": [
            "外层 i 正序遍历会导致读取尚未计算的 dp[i+1][j-1]，结果大面积漏判。",
            "面试若追问空间优化，可改用“中心扩展法”枚举 2n-1 个中心（奇数 1 个、偶数 2 个），空间降到 O(1)。",
        ],
        "anim": {
            "kind": "dp_grid",
            "title": 's = "baba" 倒序填充回文 DP 表 (1=True, 0=False)',
            "steps": [
                {
                    "rows": ["0:b", "1:a", "2:b", "3:a"],
                    "cols": ["0:b", "1:a", "2:b", "3:a"],
                    "grid": [[0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]],
                    "activeCell": [2, 2],
                    "fromCells": [],
                    "vars": {"i": "3->2", "best": "b(len=1)"},
                    "line": 8,
                    "desc": "倒序填完 i=3、i=2：单字符 (3,3) 与 (2,2) 为回文，'ba' 非回文",
                },
                {
                    "rows": ["0:b", "1:a", "2:b", "3:a"],
                    "cols": ["0:b", "1:a", "2:b", "3:a"],
                    "grid": [[0, 0, 0, 0], [0, 1, 0, 1], [0, 0, 1, 0], [0, 0, 0, 1]],
                    "activeCell": [1, 3],
                    "fromCells": [[2, 2]],
                    "vars": {"i": 1, "j": 3, "best": "aba(len=3)"},
                    "line": 10,
                    "desc": "i=1, j=3：s[1]==s[3]=='a' 且长度 3<=3，命中回文 'aba'，max_len=3",
                },
                {
                    "rows": ["0:b", "1:a", "2:b", "3:a"],
                    "cols": ["0:b", "1:a", "2:b", "3:a"],
                    "grid": [[1, 0, 1, 0], [0, 1, 0, 1], [0, 0, 1, 0], [0, 0, 0, 1]],
                    "activeCell": [0, 2],
                    "fromCells": [[1, 1]],
                    "vars": {"i": 0, "j": 2, "sub": "bab"},
                    "line": 8,
                    "desc": "i=0, j=2：s[0]==s[2]=='b'，'bab' 也是长度 3 回文",
                },
                {
                    "rows": ["0:b", "1:a", "2:b", "3:a"],
                    "cols": ["0:b", "1:a", "2:b", "3:a"],
                    "grid": [[1, 0, 1, 0], [0, 1, 0, 1], [0, 0, 1, 0], [0, 0, 0, 1]],
                    "activeCell": [0, 3],
                    "fromCells": [[1, 2]],
                    "vars": {"s[0]!=s[3]": "False", "ans": "aba"},
                    "line": 11,
                    "desc": "(0,3) 首尾 'b'!='a' 为 False，最终返回最长回文子串 'aba'",
                },
            ],
        },
    },
    "W08-494 目标和": {
        "lc": "LC 494",
        "title": "目标和",
        "difficulty": "中等",
        "pattern": "数学转化 + 0-1 背包方案计数",
        "intuition": "设加正号的子集和为 P、加负号的和为 N，由 P + N = total 且 P - N = target 推出 P = (total + target) / 2，问题立即变成“选数凑出和为 P 的方案数”。",
        "complexity": {"time": "O(N * P)", "space": "O(P)"},
        "code": """\
def find_target_sum_ways(nums: list[int], target: int) -> int:
    total = sum(nums)
    if abs(target) > total or (total + target) % 2 == 1:
        return 0
    pos = (total + target) // 2
    dp = [0] * (pos + 1)
    dp[0] = 1
    for x in nums:
        for s in range(pos, x - 1, -1):
            dp[s] += dp[s - x]
    return dp[pos]""",
        "lineNotes": [
            {"line": 3, "text": "若 |target| 超出总和或 total+target 为奇数，正数子集和不存在直接返 0"},
            {"line": 5, "text": "转化为 0-1 背包目标容量 pos = (total + target) // 2"},
            {"line": 7, "text": "凑出 0 的基础方案数是 1（什么都不选）"},
            {"line": 10, "text": "逆序累加方案数：不选 x 的方案 + 选 x 后凑 s - x 的方案"},
        ],
        "pitfalls": [
            "target 可能为负数，只判断 total < target 而不判 abs(target) > total 会算出负的 pos 导致崩溃。",
            "数组中含 0 时不要提前过滤掉 0：每个 0 可选 +0 或 -0，逆序循环 s=pos..0 会自然把方案数翻倍。",
        ],
        "anim": {
            "kind": "array_ptr",
            "title": "nums = [1, 1, 1], target = 1 -> 凑 pos = 2 的方案数",
            "steps": [
                {
                    "items": [1, 0, 0],
                    "pointers": {"s": 0},
                    "highlight": [0],
                    "done": [0],
                    "vars": {"total": 3, "pos": 2},
                    "line": 7,
                    "desc": "计算 pos=(3+1)//2=2，初始化 dp=[1, 0, 0]",
                },
                {
                    "items": [1, 1, 0],
                    "pointers": {"s": 1},
                    "highlight": [1],
                    "done": [],
                    "vars": {"x": 1, "idx": 0},
                    "line": 10,
                    "desc": "第 1 个 1：逆序更新 dp[2]+=dp[1](0), dp[1]+=dp[0](1) -> [1,1,0]",
                },
                {
                    "items": [1, 2, 1],
                    "pointers": {"s": 2},
                    "highlight": [1, 2],
                    "done": [],
                    "vars": {"x": 1, "idx": 1},
                    "line": 10,
                    "desc": "第 2 个 1：dp[2]+=1 变 1，dp[1]+=1 变 2 -> [1,2,1]",
                },
                {
                    "items": [1, 3, 3],
                    "pointers": {"s": 2},
                    "highlight": [2],
                    "done": [0, 1, 2],
                    "vars": {"x": 1, "idx": 2, "ans": 3},
                    "line": 11,
                    "desc": "第 3 个 1：dp[2]+=2 变 3，返回 dp[2]=3 种符号组合",
                },
            ],
        },
    },
    # =========================================================================
    # W09: 图论 / Trie / 矩阵技巧 (8 items)
    # =========================================================================
    "W09-200 岛屿数量": {
        "lc": "LC 200",
        "title": "岛屿数量",
        "difficulty": "中等",
        "pattern": "网格 DFS 沉岛标记",
        "intuition": "扫描整个二维网格，每碰到一块未访问的陆地 '1' 就把岛屿数 +1，并立刻用 DFS 把与它连通的整片陆地全部沉成 '0'，避免重复计数。",
        "complexity": {"time": "O(M * N)", "space": "O(M * N)"},
        "code": """\
def num_islands(grid: list[list[str]]) -> int:
    m, n = len(grid), len(grid[0])
    ans = 0

    def dfs(r: int, c: int) -> None:
        if not (0 <= r < m and 0 <= c < n) or grid[r][c] != "1":
            return
        grid[r][c] = "0"
        dfs(r + 1, c)
        dfs(r - 1, c)
        dfs(r, c + 1)
        dfs(r, c - 1)

    for r in range(m):
        for c in range(n):
            if grid[r][c] == "1":
                ans += 1
                dfs(r, c)
    return ans""",
        "lineNotes": [
            {"line": 6, "text": "越界或当前格子不是陆地 '1' 时立刻终止递归"},
            {"line": 8, "text": "在展开邻居之前原地置 '0'（沉岛），防止重复入栈死循环"},
            {"line": 16, "text": "外层每次新遇到 '1'，代表发现一个全新连通分量"},
            {"line": 18, "text": "启动 DFS 一次性淹没整座岛屿"},
        ],
        "pitfalls": [
            "网格中存放的是字符串 '1'/'0' 而不是整数 1/0，写成 grid[r][c] == 1 会永远返回 0。",
            "改用 BFS 时如果在出队时才标记已访问，同一格子会被多次入队导致超时或内存暴涨，必须在入队瞬间标记。",
        ],
        "anim": {
            "kind": "dp_grid",
            "title": 'grid = [["1","1","0"],["1","0","0"],["0","0","1"]] 沉岛计数',
            "steps": [
                {
                    "rows": ["r0", "r1", "r2"],
                    "cols": ["c0", "c1", "c2"],
                    "grid": [["1", "1", "0"], ["1", "0", "0"], ["0", "0", "1"]],
                    "activeCell": [0, 0],
                    "fromCells": [],
                    "vars": {"ans": 1, "event": "发现第 1 座岛"},
                    "line": 17,
                    "desc": "扫描到 (0,0)=='1'，ans 加为 1，启动 DFS 沉岛",
                },
                {
                    "rows": ["r0", "r1", "r2"],
                    "cols": ["c0", "c1", "c2"],
                    "grid": [["0", "1", "0"], ["0", "0", "0"], ["0", "0", "1"]],
                    "activeCell": [1, 0],
                    "fromCells": [[0, 0]],
                    "vars": {"ans": 1, "sunk": "(0,0),(1,0)"},
                    "line": 8,
                    "desc": "沉没 (0,0) 后向下访问 (1,0) 并置 '0'",
                },
                {
                    "rows": ["r0", "r1", "r2"],
                    "cols": ["c0", "c1", "c2"],
                    "grid": [["0", "0", "0"], ["0", "0", "0"], ["0", "0", "1"]],
                    "activeCell": [0, 1],
                    "fromCells": [[0, 0]],
                    "vars": {"ans": 1, "island1": "已沉没"},
                    "line": 8,
                    "desc": "向右访问 (0,1) 并置 '0'，第 1 座岛屿连通分量全部沉没",
                },
                {
                    "rows": ["r0", "r1", "r2"],
                    "cols": ["c0", "c1", "c2"],
                    "grid": [["0", "0", "0"], ["0", "0", "0"], ["0", "0", "0"]],
                    "activeCell": [2, 2],
                    "fromCells": [],
                    "vars": {"ans": 2},
                    "line": 19,
                    "desc": "继续扫描到 (2,2)=='1'，ans 加为 2 并沉没，返回岛屿数 2",
                },
            ],
        },
    },
    "W09-994 腐烂的橘子": {
        "lc": "LC 994",
        "title": "腐烂的橘子",
        "difficulty": "中等",
        "pattern": "多源 BFS 按层扩散",
        "intuition": "把第 0 分钟所有腐烂橘子(2)同时压入队列作为多源起点，并统计新鲜橘子(1)总数；每轮弹出当前整层并感染相邻新鲜橘子，fresh 归零即得最少分钟数。",
        "complexity": {"time": "O(M * N)", "space": "O(M * N)"},
        "code": """\
from collections import deque

def oranges_rotting(grid: list[list[int]]) -> int:
    m, n = len(grid), len(grid[0])
    q: deque[tuple[int, int]] = deque()
    fresh = 0
    for r in range(m):
        for c in range(n):
            if grid[r][c] == 2:
                q.append((r, c))
            elif grid[r][c] == 1:
                fresh += 1
    minutes = 0
    while q and fresh > 0:
        minutes += 1
        for _ in range(len(q)):
            r, c = q.popleft()
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < m and 0 <= nc < n and grid[nr][nc] == 1:
                    grid[nr][nc] = 2
                    fresh -= 1
                    q.append((nr, nc))
    return minutes if fresh == 0 else -1""",
        "lineNotes": [
            {"line": 9, "text": "初始把全部腐烂橘子一次性入队，实现多源同步扩散"},
            {"line": 14, "text": "循环条件同时加 fresh > 0，防止最后一层已无新鲜橘子却多加 1 分钟"},
            {"line": 16, "text": "固定本层大小 len(q)，保证每一轮精确对应过去 1 分钟"},
            {"line": 21, "text": "入队瞬间就把新鲜橘子置 2 并递减 fresh，避免重复入队"},
        ],
        "pitfalls": [
            "忘记在 while 条件里判断 fresh > 0，最后一批刚变烂的橘子还会再出队一轮导致答案多 1。",
            "初始网格里根本没有新鲜橘子（全 0 或全 2）时应返回 0 而不是 -1。",
        ],
        "anim": {
            "kind": "dp_grid",
            "title": "grid = [[2,1,1],[1,1,0],[0,1,1]] 多源 BFS",
            "steps": [
                {
                    "rows": ["r0", "r1", "r2"],
                    "cols": ["c0", "c1", "c2"],
                    "grid": [[2, 1, 1], [1, 1, 0], [0, 1, 1]],
                    "activeCell": [0, 0],
                    "fromCells": [],
                    "vars": {"min": 0, "fresh": 6, "q": "[(0,0)]"},
                    "line": 10,
                    "desc": "初始化：起点 (0,0) 入队，统计新鲜橘子 fresh=6",
                },
                {
                    "rows": ["r0", "r1", "r2"],
                    "cols": ["c0", "c1", "c2"],
                    "grid": [[2, 2, 1], [2, 1, 0], [0, 1, 1]],
                    "activeCell": [0, 1],
                    "fromCells": [[0, 0]],
                    "vars": {"min": 1, "fresh": 4, "q": "[(1,0),(0,1)]"},
                    "line": 21,
                    "desc": "第 1 分钟：(0,0) 同时感染 (0,1) 和 (1,0)，fresh 降为 4",
                },
                {
                    "rows": ["r0", "r1", "r2"],
                    "cols": ["c0", "c1", "c2"],
                    "grid": [[2, 2, 2], [2, 2, 0], [0, 1, 1]],
                    "activeCell": [1, 1],
                    "fromCells": [[0, 1], [1, 0]],
                    "vars": {"min": 2, "fresh": 2, "q": "[(1,1),(0,2)]"},
                    "line": 21,
                    "desc": "第 2 分钟：扩散感染 (0,2) 与 (1,1)，fresh 降为 2",
                },
                {
                    "rows": ["r0", "r1", "r2"],
                    "cols": ["c0", "c1", "c2"],
                    "grid": [[2, 2, 2], [2, 2, 0], [0, 2, 1]],
                    "activeCell": [2, 1],
                    "fromCells": [[1, 1]],
                    "vars": {"min": 3, "fresh": 1, "q": "[(2,1)]"},
                    "line": 21,
                    "desc": "第 3 分钟：(1,1) 向下感染 (2,1)，剩余 fresh=1",
                },
                {
                    "rows": ["r0", "r1", "r2"],
                    "cols": ["c0", "c1", "c2"],
                    "grid": [[2, 2, 2], [2, 2, 0], [0, 2, 2]],
                    "activeCell": [2, 2],
                    "fromCells": [[2, 1]],
                    "vars": {"min": 4, "fresh": 0},
                    "line": 24,
                    "desc": "第 4 分钟：(2,1) 感染 (2,2)，fresh 归零立即结束返回 4",
                },
            ],
        },
    },
    "W09-207 课程表（拓扑排序）": {
        "lc": "LC 207",
        "title": "课程表（拓扑排序）",
        "difficulty": "中等",
        "pattern": "Kahn 算法（入度表 + BFS 判环）",
        "intuition": "把先修关系 [a, b] 建成有向边 b -> a 并统计每门课入度；持续把入度为 0 的课出队并削减后继课入度，最终已修课程数等于总数说明无环。",
        "complexity": {"time": "O(V + E)", "space": "O(V + E)"},
        "code": """\
from collections import deque

def can_finish(num_courses: int, prerequisites: list[list[int]]) -> bool:
    adj: list[list[int]] = [[] for _ in range(num_courses)]
    indeg = [0] * num_courses
    for course, pre in prerequisites:
        adj[pre].append(course)
        indeg[course] += 1
    q = deque(i for i in range(num_courses) if indeg[i] == 0)
    taken = 0
    while q:
        u = q.popleft()
        taken += 1
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                q.append(v)
    return taken == num_courses""",
        "lineNotes": [
            {"line": 6, "text": "注意边方向：[course, pre] 表示先学 pre 再学 course，故连 pre -> course"},
            {"line": 9, "text": "所有无前置依赖（入度为 0）的课程作为初始 BFS 队列"},
            {"line": 15, "text": "修完 u 后释放其所有后继课程，某课入度降为 0 时立刻入队"},
            {"line": 18, "text": "若存在环，环内节点入度永远 >=1 无法入队，taken < num_courses"},
        ],
        "pitfalls": [
            "把边方向建反成 course -> pre，虽然单就判环结果一致，但到 LC 210 输出选课顺序时顺序会完全颠倒。",
            "只检查图是否有入度为 0 的起点而未统计 taken == num_courses，会漏掉“一个无环分量 + 一个独立环”的情况。",
        ],
        "anim": {
            "kind": "graph_topo",
            "title": "n=4, pre=[[1,0],[2,0],[3,1],[3,2]] Kahn 拓扑排序",
            "steps": [
                {
                    "nodes": ["0", "1", "2", "3"],
                    "edges": [[0, 1], [0, 2], [1, 3], [2, 3]],
                    "indegree": [0, 1, 1, 2],
                    "highlight": [0],
                    "done": [],
                    "auxTitle": "BFS 队列",
                    "auxItems": ["0"],
                    "vars": {"taken": 0},
                    "line": 9,
                    "desc": "建图统计入度 [0,1,1,2]，入度为 0 的课程 0 入队",
                },
                {
                    "nodes": ["0", "1", "2", "3"],
                    "edges": [[0, 1], [0, 2], [1, 3], [2, 3]],
                    "indegree": [0, 0, 0, 2],
                    "highlight": [1, 2],
                    "done": [0],
                    "auxTitle": "BFS 队列",
                    "auxItems": ["1", "2"],
                    "vars": {"u": 0, "taken": 1},
                    "line": 17,
                    "desc": "弹出课程 0，课程 1、2 入度降为 0 并入队",
                },
                {
                    "nodes": ["0", "1", "2", "3"],
                    "edges": [[0, 1], [0, 2], [1, 3], [2, 3]],
                    "indegree": [0, 0, 0, 1],
                    "highlight": [1],
                    "done": [0, 1],
                    "auxTitle": "BFS 队列",
                    "auxItems": ["2"],
                    "vars": {"u": 1, "taken": 2},
                    "line": 15,
                    "desc": "弹出课程 1，课程 3 入度由 2 减为 1，尚不能入队",
                },
                {
                    "nodes": ["0", "1", "2", "3"],
                    "edges": [[0, 1], [0, 2], [1, 3], [2, 3]],
                    "indegree": [0, 0, 0, 0],
                    "highlight": [3],
                    "done": [0, 1, 2],
                    "auxTitle": "BFS 队列",
                    "auxItems": ["3"],
                    "vars": {"u": 2, "taken": 3},
                    "line": 17,
                    "desc": "弹出课程 2，课程 3 入度归 0 入队",
                },
                {
                    "nodes": ["0", "1", "2", "3"],
                    "edges": [[0, 1], [0, 2], [1, 3], [2, 3]],
                    "indegree": [0, 0, 0, 0],
                    "highlight": [],
                    "done": [0, 1, 2, 3],
                    "auxTitle": "BFS 队列",
                    "auxItems": [],
                    "vars": {"taken": 4, "ans": True},
                    "line": 18,
                    "desc": "弹出课程 3，taken==4 等于总课程数，无环返回 True",
                },
            ],
        },
    },
    "W09-208 实现 Trie 前缀树": {
        "lc": "LC 208",
        "title": "实现 Trie（前缀树）",
        "difficulty": "中等",
        "pattern": "多叉字典树（节点 children + is_end）",
        "intuition": "把每个单词按字符拆解为树上的一条边路径，公共前缀自动共享祖先节点；用 is_end 区分“完整单词终点”和“普通前缀中间节点”。",
        "complexity": {"time": "O(L)（单次操作）", "space": "O(所有节点数 * 字符集)"},
        "code": """\
class TrieNode:
    def __init__(self) -> None:
        self.children: dict[str, TrieNode] = {}
        self.is_end = False

class Trie:
    def __init__(self) -> None:
        self.root = TrieNode()

    def insert(self, word: str) -> None:
        node = self.root
        for ch in word:
            node = node.children.setdefault(ch, TrieNode())
        node.is_end = True

    def _find(self, prefix: str) -> TrieNode | None:
        node = self.root
        for ch in prefix:
            if ch not in node.children:
                return None
            node = node.children[ch]
        return node

    def search(self, word: str) -> bool:
        node = self._find(word)
        return node is not None and node.is_end

    def starts_with(self, prefix: str) -> bool:
        return self._find(prefix) is not None""",
        "lineNotes": [
            {"line": 13, "text": "setdefault 一步完成“若字符边不存在则新建节点并下潜”"},
            {"line": 14, "text": "单词最后一个字符所在节点打上 is_end=True 标记"},
            {"line": 16, "text": "抽取公共助手 _find，复用 search 与 starts_with 的遍历逻辑"},
            {"line": 26, "text": "search 不仅要求路径存在，还必须校验 node.is_end 为真"},
        ],
        "pitfalls": [
            "search 忘记检查 node.is_end，插入 'apple' 后查 'app' 会误返回 True。",
            "在 TrieNode.__init__ 里把 children 错写成类属性 dict，会导致所有节点共享同一张子表。",
        ],
        "anim": {
            "kind": "graph_topo",
            "title": 'insert("ap"), insert("app"), search("app"), starts_with("a")',
            "steps": [
                {
                    "nodes": ["root", "a", "p*"],
                    "edges": [[0, 1], [1, 2]],
                    "indegree": [0, 1, 1],
                    "highlight": [1, 2],
                    "done": [0, 1, 2],
                    "auxTitle": "当前操作",
                    "auxItems": ['insert("ap")'],
                    "vars": {"end": "p*(True)"},
                    "line": 14,
                    "desc": '插入 "ap"：新建路径 root->a->p，并在节点 p 打上终结标记 *',
                },
                {
                    "nodes": ["root", "a", "p*", "p*"],
                    "edges": [[0, 1], [1, 2], [2, 3]],
                    "indegree": [0, 1, 1, 1],
                    "highlight": [3],
                    "done": [0, 1, 2, 3],
                    "auxTitle": "当前操作",
                    "auxItems": ['insert("app")'],
                    "vars": {"reuse": "a->p", "new": "p*"},
                    "line": 13,
                    "desc": '插入 "app"：复用已有前缀 a->p，只新建末位节点 p 并标 is_end=True',
                },
                {
                    "nodes": ["root", "a", "p*", "p*"],
                    "edges": [[0, 1], [1, 2], [2, 3]],
                    "indegree": [0, 1, 1, 1],
                    "highlight": [0, 1, 2, 3],
                    "done": [3],
                    "auxTitle": "匹配路径",
                    "auxItems": ["a", "p", "p"],
                    "vars": {"search": "app", "is_end": True, "ret": True},
                    "line": 26,
                    "desc": 'search("app") 走完 root->a->p->p 且 is_end=True，返回 True',
                },
                {
                    "nodes": ["root", "a", "p*", "p*"],
                    "edges": [[0, 1], [1, 2], [2, 3]],
                    "indegree": [0, 1, 1, 1],
                    "highlight": [0, 1],
                    "done": [1],
                    "auxTitle": "匹配路径",
                    "auxItems": ["a"],
                    "vars": {"starts_with": "a", "ret": True},
                    "line": 29,
                    "desc": 'starts_with("a") 命中节点 a（不要求 is_end），返回 True',
                },
            ],
        },
    },
    "W09-73 矩阵置零": {
        "lc": "LC 73",
        "title": "矩阵置零",
        "difficulty": "中等",
        "pattern": "首行首列充当 O(1) 标记位",
        "intuition": "先用两个布尔量记录第 0 行和第 0 列原本是否含 0，再把内部矩阵中每个 0 投影到对应的 matrix[r][0] 和 matrix[0][c] 上，最后先清内部再清首行首列。",
        "complexity": {"time": "O(M * N)", "space": "O(1)"},
        "code": """\
def set_zeroes(matrix: list[list[int]]) -> None:
    m, n = len(matrix), len(matrix[0])
    row0_zero = any(matrix[0][c] == 0 for c in range(n))
    col0_zero = any(matrix[r][0] == 0 for r in range(m))
    for r in range(1, m):
        for c in range(1, n):
            if matrix[r][c] == 0:
                matrix[r][0] = matrix[0][c] = 0
    for r in range(1, m):
        for c in range(1, n):
            if matrix[r][0] == 0 or matrix[0][c] == 0:
                matrix[r][c] = 0
    if row0_zero:
        for c in range(n):
            matrix[0][c] = 0
    if col0_zero:
        for r in range(m):
            matrix[r][0] = 0""",
        "lineNotes": [
            {"line": 3, "text": "先保存首行与首列原本是否含 0，避免后续写标记把原信息覆盖"},
            {"line": 8, "text": "用首列记“该行要置零”，用首行记“该列要置零”，实现 O(1) 空间"},
            {"line": 12, "text": "根据标记位只清理内部子矩阵 [1..m-1] x [1..n-1]"},
            {"line": 13, "text": "最后才根据 row0_zero/col0_zero 清理首行与首列"},
        ],
        "pitfalls": [
            "边扫描边直接把整行整列置 0，后续扫描会把新置的 0 当成原始 0，引发连锁反应把全矩阵清空。",
            "先清首行/首列再清内部，会破坏保存在首行/首列中的标记信息。",
        ],
        "anim": {
            "kind": "dp_grid",
            "title": "matrix = [[1,1,1],[1,0,1],[1,1,1]] 原地置零",
            "steps": [
                {
                    "rows": ["r0", "r1", "r2"],
                    "cols": ["c0", "c1", "c2"],
                    "grid": [[1, 1, 1], [1, 0, 1], [1, 1, 1]],
                    "activeCell": [1, 1],
                    "fromCells": [],
                    "vars": {"row0_zero": False, "col0_zero": False},
                    "line": 4,
                    "desc": "检查首行首列均无 0，随后扫描内部发现 (1,1)==0",
                },
                {
                    "rows": ["r0", "r1", "r2"],
                    "cols": ["c0", "c1", "c2"],
                    "grid": [[1, 0, 1], [0, 0, 1], [1, 1, 1]],
                    "activeCell": [1, 1],
                    "fromCells": [[1, 0], [0, 1]],
                    "vars": {"mark": "m[1][0]=0, m[0][1]=0"},
                    "line": 8,
                    "desc": "把 (1,1) 的 0 投影到行首 (1,0) 和列首 (0,1) 作为标记位",
                },
                {
                    "rows": ["r0", "r1", "r2"],
                    "cols": ["c0", "c1", "c2"],
                    "grid": [[1, 0, 1], [0, 0, 0], [1, 0, 1]],
                    "activeCell": [1, 2],
                    "fromCells": [[1, 0], [0, 1]],
                    "vars": {"clear": "内部第 1 行与第 1 列"},
                    "line": 12,
                    "desc": "二次扫描内部矩阵，将 (1,2) 和 (2,1) 按首行首列标记置 0",
                },
                {
                    "rows": ["r0", "r1", "r2"],
                    "cols": ["c0", "c1", "c2"],
                    "grid": [[1, 0, 1], [0, 0, 0], [1, 0, 1]],
                    "activeCell": [0, 0],
                    "fromCells": [],
                    "vars": {"done": True},
                    "line": 18,
                    "desc": "row0_zero/col0_zero 均为 False 保持不变，原地置零完成",
                },
            ],
        },
    },
    "W09-54 螺旋矩阵": {
        "lc": "LC 54",
        "title": "螺旋矩阵",
        "difficulty": "中等",
        "pattern": "四边界收缩模拟（top/bottom/left/right）",
        "intuition": "维护上下左右四条闭区间边界，按“上行右走 -> 右列下走 -> 下行左走 -> 左列上走”的顺序逐层剥洋葱，每走完一条边立刻收缩对应边界并及时判停。",
        "complexity": {"time": "O(M * N)", "space": "O(1)（不含输出）"},
        "code": """\
def spiral_order(matrix: list[list[int]]) -> list[int]:
    top, bottom = 0, len(matrix) - 1
    left, right = 0, len(matrix[0]) - 1
    res: list[int] = []
    while top <= bottom and left <= right:
        for c in range(left, right + 1):
            res.append(matrix[top][c])
        top += 1
        for r in range(top, bottom + 1):
            res.append(matrix[r][right])
        right -= 1
        if top <= bottom:
            for c in range(right, left - 1, -1):
                res.append(matrix[bottom][c])
            bottom -= 1
        if left <= right:
            for r in range(bottom, top - 1, -1):
                res.append(matrix[r][left])
            left += 1
    return res""",
        "lineNotes": [
            {"line": 2, "text": "用闭区间 [top, bottom] 和 [left, right] 精确框定未遍历子矩阵"},
            {"line": 8, "text": "走完顶行立刻 top += 1，保证右列从新 top 开始不重复取右上角"},
            {"line": 12, "text": "走底行前必须再次校验 top <= bottom，防单行矩形往返重复读取"},
            {"line": 16, "text": "走左列前必须再次校验 left <= right，防单列矩形重复读取"},
        ],
        "pitfalls": [
            "对非方阵（如 1x3 或 3x1）漏掉第 3、4 步前的 if top <= bottom 和 if left <= right 判断，会导致重复输出元素。",
            "倒序 range 终点漏减 1（写成 range(right, left, -1)），会漏掉左端点元素。",
        ],
        "anim": {
            "kind": "dp_grid",
            "title": "3x3 矩阵四边界剥洋葱遍历",
            "steps": [
                {
                    "rows": ["r0", "r1", "r2"],
                    "cols": ["c0", "c1", "c2"],
                    "grid": [[1, 2, 3], [4, 5, 6], [7, 8, 9]],
                    "activeCell": [0, 2],
                    "fromCells": [[0, 0], [0, 1]],
                    "vars": {"dir": "右", "top": 1, "res": "[1,2,3]"},
                    "line": 8,
                    "desc": "顶行从左到右收集 [1, 2, 3]，top 收缩为 1",
                },
                {
                    "rows": ["r0", "r1", "r2"],
                    "cols": ["c0", "c1", "c2"],
                    "grid": [[1, 2, 3], [4, 5, 6], [7, 8, 9]],
                    "activeCell": [2, 2],
                    "fromCells": [[1, 2]],
                    "vars": {"dir": "下", "right": 1, "res": "[1,2,3,6,9]"},
                    "line": 11,
                    "desc": "右列从上到下收集 [6, 9]，right 收缩为 1",
                },
                {
                    "rows": ["r0", "r1", "r2"],
                    "cols": ["c0", "c1", "c2"],
                    "grid": [[1, 2, 3], [4, 5, 6], [7, 8, 9]],
                    "activeCell": [2, 0],
                    "fromCells": [[2, 1]],
                    "vars": {"dir": "左", "bottom": 1, "res": "[...,8,7]"},
                    "line": 15,
                    "desc": "底行从右到左收集 [8, 7]，bottom 收缩为 1",
                },
                {
                    "rows": ["r0", "r1", "r2"],
                    "cols": ["c0", "c1", "c2"],
                    "grid": [[1, 2, 3], [4, 5, 6], [7, 8, 9]],
                    "activeCell": [1, 0],
                    "fromCells": [],
                    "vars": {"dir": "上", "left": 1, "res": "[...,8,7,4]"},
                    "line": 19,
                    "desc": "左列向上收集 [4]，left 收缩为 1，外圈剥离完毕",
                },
                {
                    "rows": ["r0", "r1", "r2"],
                    "cols": ["c0", "c1", "c2"],
                    "grid": [[1, 2, 3], [4, 5, 6], [7, 8, 9]],
                    "activeCell": [1, 1],
                    "fromCells": [],
                    "vars": {"res": "[1,2,3,6,9,8,7,4,5]"},
                    "line": 20,
                    "desc": "第二圈仅剩中心元素 5，收集后边界交叉结束",
                },
            ],
        },
    },
    "W09-48 旋转图像": {
        "lc": "LC 48",
        "title": "旋转图像",
        "difficulty": "中等",
        "pattern": "主对角线转置 + 逐行左右翻转",
        "intuition": "顺时针旋转 90° 在坐标上等价于 (r, c) -> (c, n-1-r)：拆成“先沿主对角线转置 (r,c)->(c,r)，再把每一行左右反转”，代码极简且零出错。",
        "complexity": {"time": "O(N^2)", "space": "O(1)"},
        "code": """\
def rotate(matrix: list[list[int]]) -> None:
    n = len(matrix)
    for r in range(n):
        for c in range(r + 1, n):
            matrix[r][c], matrix[c][r] = matrix[c][r], matrix[r][c]
    for row in matrix:
        row.reverse()""",
        "lineNotes": [
            {"line": 4, "text": "c 从 r + 1 开始只遍历上三角，防止每个元素被交换两次又换回去"},
            {"line": 5, "text": "沿主对角线原地转置，把原第 r 行搬到第 r 列"},
            {"line": 7, "text": "每行原地 reverse()，完成顺时针 90 度旋转（若逆时针 90 度则改上下翻转）"},
        ],
        "pitfalls": [
            "转置内循环写成 range(n) 会把上三角和下三角各换一遍，最终矩阵纹丝不动。",
            "搞混翻转顺序：先转置再左右翻转是顺时针 90°；先上下翻转再转置也是顺时针 90°，而先转置再上下翻转则是逆时针 90°。",
        ],
        "anim": {
            "kind": "dp_grid",
            "title": "3x3 矩阵原地顺时针旋转 90°",
            "steps": [
                {
                    "rows": ["r0", "r1", "r2"],
                    "cols": ["c0", "c1", "c2"],
                    "grid": [[1, 2, 3], [4, 5, 6], [7, 8, 9]],
                    "activeCell": [0, 1],
                    "fromCells": [[1, 0]],
                    "vars": {"phase": "初始矩阵"},
                    "line": 3,
                    "desc": "初始 3x3 矩阵，准备沿主对角线交换上三角与下三角",
                },
                {
                    "rows": ["r0", "r1", "r2"],
                    "cols": ["c0", "c1", "c2"],
                    "grid": [[1, 4, 7], [2, 5, 6], [3, 8, 9]],
                    "activeCell": [0, 2],
                    "fromCells": [[2, 0]],
                    "vars": {"swap": "(0,1)<->(1,0), (0,2)<->(2,0)"},
                    "line": 5,
                    "desc": "第 0 行转置：交换 2↔4、3↔7",
                },
                {
                    "rows": ["r0", "r1", "r2"],
                    "cols": ["c0", "c1", "c2"],
                    "grid": [[1, 4, 7], [2, 5, 8], [3, 6, 9]],
                    "activeCell": [1, 2],
                    "fromCells": [[2, 1]],
                    "vars": {"swap": "(1,2)<->(2,1)", "phase": "转置完成"},
                    "line": 5,
                    "desc": "交换 6↔8，完成整个矩阵的原地转置",
                },
                {
                    "rows": ["r0", "r1", "r2"],
                    "cols": ["c0", "c1", "c2"],
                    "grid": [[7, 4, 1], [8, 5, 2], [9, 6, 3]],
                    "activeCell": [0, 0],
                    "fromCells": [[0, 2]],
                    "vars": {"phase": "逐行 reverse 完成"},
                    "line": 7,
                    "desc": "每一行原地左右反转，得到顺时针旋转 90° 的最终图像",
                },
            ],
        },
    },
    "W09-240 搜索二维矩阵 II": {
        "lc": "LC 240",
        "title": "搜索二维矩阵 II",
        "difficulty": "中等",
        "pattern": "Z 字形右上角单调淘汰",
        "intuition": "从右上角出发看矩阵就像一棵二叉搜索树：当前值大于 target 就淘汰整列左移 c-=1，小于 target 就淘汰整行下移 r+=1，每步严格排除一行或一列。",
        "complexity": {"time": "O(M + N)", "space": "O(1)"},
        "code": """\
def search_matrix(matrix: list[list[int]], target: int) -> bool:
    m, n = len(matrix), len(matrix[0])
    r, c = 0, n - 1
    while r < m and c >= 0:
        val = matrix[r][c]
        if val == target:
            return True
        if val > target:
            c -= 1
        else:
            r += 1
    return False""",
        "lineNotes": [
            {"line": 3, "text": "选择右上角（或左下角）作为起点，保证两方向一增一减具有唯一排除性"},
            {"line": 4, "text": "只要还在网格边界内就持续缩小搜索矩形"},
            {"line": 9, "text": "当前列最小值都大于 target，整列淘汰，向左移动一列"},
            {"line": 11, "text": "当前行最大值都小于 target，整行淘汰，向下移动一行"},
        ],
        "pitfalls": [
            "从左上角或右下角出发时两个方向同增或同减，无法确定排除哪边，会陷入分支搜索。",
            "和 LC 74（全局一维有序可直接二分）混淆：本题只保证行列各自有序，下一行首元素可能小于上一行尾元素。",
        ],
        "anim": {
            "kind": "dp_grid",
            "title": "matrix = [[1,4,7],[2,5,8],[3,6,9]], target = 5",
            "steps": [
                {
                    "rows": ["r0", "r1", "r2"],
                    "cols": ["c0", "c1", "c2"],
                    "grid": [[1, 4, 7], [2, 5, 8], [3, 6, 9]],
                    "activeCell": [0, 2],
                    "fromCells": [],
                    "vars": {"pos": "(0,2)", "val": 7, "target": 5},
                    "line": 3,
                    "desc": "从右上角 (0,2)=7 出发：7 > 5，淘汰第 2 列，向左移",
                },
                {
                    "rows": ["r0", "r1", "r2"],
                    "cols": ["c0", "c1", "c2"],
                    "grid": [[1, 4, 7], [2, 5, 8], [3, 6, 9]],
                    "activeCell": [0, 1],
                    "fromCells": [[0, 2]],
                    "vars": {"pos": "(0,1)", "val": 4, "target": 5},
                    "line": 9,
                    "desc": "到达 (0,1)=4：4 < 5，说明第 0 行剩余数都偏小，淘汰第 0 行下移",
                },
                {
                    "rows": ["r0", "r1", "r2"],
                    "cols": ["c0", "c1", "c2"],
                    "grid": [[1, 4, 7], [2, 5, 8], [3, 6, 9]],
                    "activeCell": [1, 1],
                    "fromCells": [[0, 1]],
                    "vars": {"pos": "(1,1)", "val": 5, "target": 5},
                    "line": 7,
                    "desc": "到达 (1,1)=5 == target，精确命中！",
                },
                {
                    "rows": ["r0", "r1", "r2"],
                    "cols": ["c0", "c1", "c2"],
                    "grid": [[1, 4, 7], [2, 5, 8], [3, 6, 9]],
                    "activeCell": [1, 1],
                    "fromCells": [[0, 2], [0, 1]],
                    "vars": {"steps": 3, "ans": True},
                    "line": 7,
                    "desc": "仅用 3 步 O(M+N) 单调淘汰路径找到目标 5，返回 True",
                },
            ],
        },
    },
    # =========================================================================
    # W10: 困难题与综合压轴 (6 items)
    # =========================================================================
    "W10-二刷前 9 周标红错题 + 补 25 K 个一组翻转链表": {
        "lc": "LC 25",
        "title": "K 个一组翻转链表（+ 标红错题二刷）",
        "difficulty": "困难",
        "pattern": "分组探测 + 区间反转 + 哑节点重连",
        "intuition": "每次从 group_prev 向后数 k 步确认凑够一组，记住下一组开头 nxt，把当前组 [start..kth] 原地反转后再接回前后指针，不足 k 个直接原样保留。",
        "complexity": {"time": "O(N)", "space": "O(1)"},
        "code": """\
class ListNode:
    def __init__(self, val: int = 0, next: "ListNode | None" = None):
        self.val, self.next = val, next

def reverse_k_group(head: ListNode | None, k: int) -> ListNode | None:
    dummy = ListNode(0, head)
    group_prev = dummy
    while True:
        kth = group_prev
        for _ in range(k):
            kth = kth.next
            if not kth:
                return dummy.next
        group_next = kth.next
        prev, cur = group_next, group_prev.next
        while cur is not group_next:
            nxt = cur.next
            cur.next = prev
            prev, cur = cur, nxt
        tail = group_prev.next
        group_prev.next = kth
        group_prev = tail""",
        "lineNotes": [
            {"line": 10, "text": "先探路走 k 步找到本组尾节点 kth；不足 k 个直接返回 dummy.next"},
            {"line": 15, "text": "妙招：将组内反转的 prev 初值设为 group_next，反转完自动接好后继"},
            {"line": 16, "text": "组内逐节点原地头插翻转，直到 cur 撞上 group_next 停止"},
            {"line": 20, "text": "原组头变为新组尾 tail，把 group_prev 推进到 tail 进入下一组"},
        ],
        "pitfalls": [
            "反转完本组后忘记把 group_prev.next 改指向新组头 kth，导致链表断链或死循环。",
            "未提前用 tail = group_prev.next 存下原组头，改完 group_prev.next 后丢失下一组的 group_prev 位置。",
        ],
        "anim": {
            "kind": "linked_list",
            "title": "1 -> 2 -> 3 -> 4 -> 5, k = 2 分组翻转",
            "steps": [
                {
                    "items": ["D", "1", "2", "3", "4", "5"],
                    "pointers": {"gp": 0, "kth": 2, "gn": 3},
                    "highlight": [1, 2],
                    "done": [],
                    "vars": {"k": 2, "group": "[1, 2]"},
                    "line": 14,
                    "desc": "探路 2 步锁定第 1 组 [1,2]，kth=2，下一组头 group_next=3",
                },
                {
                    "items": ["D", "2", "1", "3", "4", "5"],
                    "pointers": {"gp": 2},
                    "highlight": [1, 2],
                    "done": [1, 2],
                    "vars": {"link": "D->2->1->3", "gp": "1"},
                    "line": 22,
                    "desc": "翻转 [1,2] 为 2->1 并自动接上 3，group_prev 推进到新尾 1",
                },
                {
                    "items": ["D", "2", "1", "3", "4", "5"],
                    "pointers": {"gp": 2, "kth": 4, "gn": 5},
                    "highlight": [3, 4],
                    "done": [1, 2],
                    "vars": {"group": "[3, 4]", "gn": "5"},
                    "line": 14,
                    "desc": "探路 2 步锁定第 2 组 [3,4]，kth=4，group_next=5",
                },
                {
                    "items": ["D", "2", "1", "4", "3", "5"],
                    "pointers": {"gp": 4},
                    "highlight": [3, 4],
                    "done": [1, 2, 3, 4],
                    "vars": {"link": "1->4->3->5", "gp": "3"},
                    "line": 22,
                    "desc": "翻转 [3,4] 为 4->3->5，group_prev 推进到新尾 3",
                },
                {
                    "items": ["D", "2", "1", "4", "3", "5"],
                    "pointers": {"gp": 4, "cur": 5},
                    "highlight": [5],
                    "done": [1, 2, 3, 4, 5],
                    "vars": {"remain": 1, "ret": "2->1->4->3->5"},
                    "line": 13,
                    "desc": "剩余仅 1 个节点不足 k=2，保持 5 原序并直接返回 dummy.next",
                },
            ],
        },
    },
    "W10-148 排序链表": {
        "lc": "LC 148",
        "title": "排序链表",
        "difficulty": "中等",
        "pattern": "快慢指针找中点 + 链表归并排序",
        "intuition": "链表不支持随机访问但极适合归并排序：用快慢指针把链表对半断开，递归排好左右两半，再用哑节点线性合并两条有序链表。",
        "complexity": {"time": "O(N log N)", "space": "O(log N)（自底向上可 O(1)）"},
        "code": """\
class ListNode:
    def __init__(self, val: int = 0, next: "ListNode | None" = None):
        self.val, self.next = val, next

def sort_list(head: ListNode | None) -> ListNode | None:
    if not head or not head.next:
        return head
    slow, fast = head, head.next
    while fast and fast.next:
        slow, fast = slow.next, fast.next.next
    mid = slow.next
    slow.next = None
    left = sort_list(head)
    right = sort_list(mid)
    dummy = cur = ListNode()
    while left and right:
        if left.val <= right.val:
            cur.next, left = left, left.next
        else:
            cur.next, right = right, right.next
        cur = cur.next
    cur.next = left or right
    return dummy.next""",
        "lineNotes": [
            {"line": 6, "text": "空链表或单节点天然有序，是归并递归的终止条件"},
            {"line": 8, "text": "fast 从 head.next 起步，保证 2 个节点时 slow 停在第 1 个从而能对半分"},
            {"line": 12, "text": "务必 slow.next = None 断链，否则左半段仍连着右半段会无限递归"},
            {"line": 15, "text": "经典双指针合并两个升序链表，尾部直接挂上剩余非空段"},
        ],
        "pitfalls": [
            "fast 初始化成 head 而非 head.next：遇到 2 个节点链表时 slow 会停在第 2 个，断链后左半仍为 2 个节点导致栈溢出。",
            "忘记写 slow.next = None 切断左右两半连接。",
        ],
        "anim": {
            "kind": "linked_list",
            "title": "4 -> 2 -> 1 -> 3 链表归并排序",
            "steps": [
                {
                    "items": ["4", "2", "1", "3"],
                    "pointers": {"slow": 1, "fast": 3},
                    "highlight": [1],
                    "done": [],
                    "auxTitle": "切分左右段",
                    "auxItems": ["4->2", "1->3"],
                    "vars": {"mid": "1"},
                    "line": 12,
                    "desc": "快慢指针找到中点 slow=2，断链切成左段 [4,2] 与右段 [1,3]",
                },
                {
                    "items": ["2", "4", "|", "1", "3"],
                    "pointers": {"L": 0, "R": 3},
                    "highlight": [0, 1],
                    "done": [0, 1],
                    "auxTitle": "左段递归结果",
                    "auxItems": ["2->4"],
                    "vars": {"left": "2->4"},
                    "line": 13,
                    "desc": "左段 [4] 与 [2] 归并得到有序链表 2->4",
                },
                {
                    "items": ["2", "4", "|", "1", "3"],
                    "pointers": {"L": 0, "R": 3},
                    "highlight": [3, 4],
                    "done": [0, 1, 3, 4],
                    "auxTitle": "右段递归结果",
                    "auxItems": ["1->3"],
                    "vars": {"right": "1->3"},
                    "line": 14,
                    "desc": "右段 [1] 与 [3] 归并得到有序链表 1->3",
                },
                {
                    "items": ["1", "2", "3", "4"],
                    "pointers": {"cur": 3},
                    "highlight": [0, 1, 2, 3],
                    "done": [0, 1, 2, 3],
                    "auxTitle": "合并结果",
                    "auxItems": ["1->2->3->4"],
                    "vars": {"cmp": "1<2<3<4"},
                    "line": 23,
                    "desc": "双指针按序合并 2->4 与 1->3，返回最终有序链表 1->2->3->4",
                },
            ],
        },
    },
    "W10-23 合并 K 个升序链表": {
        "lc": "LC 23",
        "title": "合并 K 个升序链表",
        "difficulty": "困难",
        "pattern": "最小堆（K 路归并）",
        "intuition": "把 K 条链表的当前头节点都放进大小为 K 的最小堆，每次 O(log K) 弹出最小节点接到结果链表末尾，并把它在原链表中的下一个节点压回堆中。",
        "complexity": {"time": "O(N log K)", "space": "O(K)"},
        "code": """\
import heapq

class ListNode:
    def __init__(self, val: int = 0, next: "ListNode | None" = None):
        self.val, self.next = val, next

def merge_k_lists(lists: list[ListNode | None]) -> ListNode | None:
    heap: list[tuple[int, int, ListNode]] = []
    for i, node in enumerate(lists):
        if node:
            heapq.heappush(heap, (node.val, i, node))
    dummy = cur = ListNode()
    while heap:
        _, i, node = heapq.heappop(heap)
        cur.next = node
        cur = cur.next
        if node.next:
            heapq.heappush(heap, (node.next.val, i, node.next))
    return dummy.next""",
        "lineNotes": [
            {"line": 11, "text": "元组放入唯一编号 i 作 tie-breaker，防止 val 相等时 Python 比较 ListNode 报错"},
            {"line": 14, "text": "堆顶永远是 K 条链表当前头节点中的全局最小值"},
            {"line": 15, "text": "将最小节点尾插到结果链表并推进 cur"},
            {"line": 18, "text": "若该节点还有后继，立即把后继压入堆中维持候选集"},
        ],
        "pitfalls": [
            "Python 3 中 heapq.heappush(heap, (node.val, node)) 遇到两个节点 val 相等时会报 TypeError: '<' not supported between instances of 'ListNode'。",
            "未过滤 lists 中的 None 空链表，直接访问 node.val 会报 AttributeError。",
        ],
        "anim": {
            "kind": "linked_list",
            "title": "lists = [[1->4], [2->5], [3]] 最小堆 K 路归并",
            "steps": [
                {
                    "items": ["D"],
                    "pointers": {"cur": 0},
                    "highlight": [0],
                    "done": [],
                    "auxTitle": "最小堆 heap",
                    "auxItems": ["(1,L0)", "(2,L1)", "(3,L2)"],
                    "vars": {"k": 3},
                    "line": 11,
                    "desc": "三条非空链表的头节点 1, 2, 3 全部入最小堆",
                },
                {
                    "items": ["D", "1"],
                    "pointers": {"cur": 1},
                    "highlight": [1],
                    "done": [1],
                    "auxTitle": "最小堆 heap",
                    "auxItems": ["(2,L1)", "(3,L2)", "(4,L0)"],
                    "vars": {"pop": 1, "push": 4},
                    "line": 18,
                    "desc": "弹出最小节点 1 接入结果，并将 L0 后继 4 压回堆中",
                },
                {
                    "items": ["D", "1", "2"],
                    "pointers": {"cur": 2},
                    "highlight": [2],
                    "done": [1, 2],
                    "auxTitle": "最小堆 heap",
                    "auxItems": ["(3,L2)", "(4,L0)", "(5,L1)"],
                    "vars": {"pop": 2, "push": 5},
                    "line": 18,
                    "desc": "弹出最小节点 2 接入结果，并将 L1 后继 5 压回堆中",
                },
                {
                    "items": ["D", "1", "2", "3"],
                    "pointers": {"cur": 3},
                    "highlight": [3],
                    "done": [1, 2, 3],
                    "auxTitle": "最小堆 heap",
                    "auxItems": ["(4,L0)", "(5,L1)"],
                    "vars": {"pop": 3, "push": "None"},
                    "line": 14,
                    "desc": "弹出 3 接入结果，L2 已到末尾无需入堆",
                },
                {
                    "items": ["D", "1", "2", "3", "4", "5"],
                    "pointers": {"cur": 5},
                    "highlight": [4, 5],
                    "done": [1, 2, 3, 4, 5],
                    "auxTitle": "最小堆 heap",
                    "auxItems": [],
                    "vars": {"ret": "1->2->3->4->5"},
                    "line": 19,
                    "desc": "依次弹出 4 和 5，堆空结束，返回合并后的升序链表",
                },
            ],
        },
    },
    "W10-41 缺失的第一个正数": {
        "lc": "LC 41",
        "title": "缺失的第一个正数",
        "difficulty": "困难",
        "pattern": "原地哈希（循环置换归位）",
        "intuition": "长度为 N 的数组缺失的第一个正数一定落在 [1, N+1]；把每个值在 [1, N] 内的数 x 不断交换到它该待的下标 x - 1，最后第一个 nums[i] != i + 1 的位置就是答案。",
        "complexity": {"time": "O(N)", "space": "O(1)"},
        "code": """\
def first_missing_positive(nums: list[int]) -> int:
    n = len(nums)
    for i in range(n):
        while 1 <= nums[i] <= n and nums[nums[i] - 1] != nums[i]:
            idx = nums[i] - 1
            nums[i], nums[idx] = nums[idx], nums[i]
    for i, x in enumerate(nums):
        if x != i + 1:
            return i + 1
    return n + 1""",
        "lineNotes": [
            {"line": 4, "text": "只在值落入 [1, n] 且目标槽位还没放对数字时才交换，避免重复值死循环"},
            {"line": 5, "text": "先用局部变量 idx 保存目标下标，防止元组解包修改 nums[i] 后索引错位"},
            {"line": 8, "text": "二次扫描：首个没坐对主人的槽位 i 对应的正数 i + 1 即答案"},
            {"line": 10, "text": "若 1..n 全部就位，说明缺失的是 n + 1"},
        ],
        "pitfalls": [
            "Python 直接写 nums[i], nums[nums[i]-1] = nums[nums[i]-1], nums[i] 会因为先改了 nums[i] 再算右侧索引 nums[i]-1 导致交换错槽位甚至死循环！",
            "把 while 条件写成 nums[i] != i + 1 而非 nums[nums[i] - 1] != nums[i]，遇到重复元素 [1, 1] 会无限原地互换死循环。",
        ],
        "anim": {
            "kind": "array_ptr",
            "title": "nums = [3, 4, -1, 1] 原地置换归位",
            "steps": [
                {
                    "items": [3, 4, -1, 1],
                    "pointers": {"i": 0, "idx": 2},
                    "highlight": [0, 2],
                    "done": [],
                    "vars": {"swap": "nums[0]=3 <-> nums[2]=-1"},
                    "line": 6,
                    "desc": "i=0 值 3 应回下标 2：交换 3 与 -1，数组变为 [-1, 4, 3, 1]",
                },
                {
                    "items": [-1, 4, 3, 1],
                    "pointers": {"i": 1, "idx": 3},
                    "highlight": [1, 3],
                    "done": [2],
                    "vars": {"swap": "nums[1]=4 <-> nums[3]=1"},
                    "line": 6,
                    "desc": "i=0 为 -1 跳过；i=1 值 4 应回下标 3：交换 4 与 1",
                },
                {
                    "items": [-1, 1, 3, 4],
                    "pointers": {"i": 1, "idx": 0},
                    "highlight": [1, 0],
                    "done": [2, 3],
                    "vars": {"swap": "nums[1]=1 <-> nums[0]=-1"},
                    "line": 6,
                    "desc": "i=1 新换来的 1 仍需归位到下标 0：继续 while 交换 1 与 -1",
                },
                {
                    "items": [1, -1, 3, 4],
                    "pointers": {"i": 1},
                    "highlight": [1],
                    "done": [0, 2, 3],
                    "vars": {"nums[1]": -1, "expect": 2, "ans": 2},
                    "line": 9,
                    "desc": "归位结束得 [1, -1, 3, 4]：二次扫描发现下标 1 不是 2，返回 2",
                },
            ],
        },
    },
    "W10-76 最小覆盖子串": {
        "lc": "LC 76",
        "title": "最小覆盖子串",
        "difficulty": "困难",
        "pattern": "不定长滑动窗口 + 字符频次计数",
        "intuition": "右指针不断扩张纳入字符直到覆盖 t 的全部需求频次（valid == len(need)），此时左指针尽可能收缩踢出多余字符并刷新最短窗口。",
        "complexity": {"time": "O(|S| + |T|)", "space": "O(|Σ|)"},
        "code": """\
from collections import Counter

def min_window(s: str, t: str) -> str:
    need = Counter(t)
    win: dict[str, int] = {}
    valid = 0
    left = 0
    best_l, best_len = 0, len(s) + 1
    for right, ch in enumerate(s):
        if ch in need:
            win[ch] = win.get(ch, 0) + 1
            if win[ch] == need[ch]:
                valid += 1
        while valid == len(need):
            if right - left + 1 < best_len:
                best_l, best_len = left, right - left + 1
            out = s[left]
            left += 1
            if out in need:
                if win[out] == need[out]:
                    valid -= 1
                win[out] -= 1
    return "" if best_len > len(s) else s[best_l : best_l + best_len]""",
        "lineNotes": [
            {"line": 4, "text": "need 记录 t 中每种字符的目标频次，len(need) 是需达标的字符种类数"},
            {"line": 12, "text": "仅当某字符频次恰好从 need[ch]-1 达到 need[ch] 时才给 valid + 1"},
            {"line": 14, "text": "所有字符种类全部达标后，循环左移 left 压榨最短合法窗口"},
            {"line": 20, "text": "移出字符前若恰好处于达标临界值，先把 valid 减 1 再递减计数"},
        ],
        "pitfalls": [
            "用 len(t) 而不是 len(need) 与 valid 比较：当 t 含重复字符如 'AA' 时永远无法满足 valid == 2。",
            "每次发现窗口达标就在内层调用 s[left:right+1] 切片保存答案，会把时间退化到 O(|S|^2)，应只存下标和长度。",
        ],
        "anim": {
            "kind": "array_ptr",
            "title": 's = "ADOBECBA", t = "ABC" 最小覆盖子串',
            "steps": [
                {
                    "items": ["A", "D", "O", "B", "E", "C", "B", "A"],
                    "pointers": {"L": 0, "R": 3},
                    "highlight": [0, 3],
                    "done": [],
                    "window": [0, 3],
                    "auxTitle": "达标计数",
                    "auxItems": ["A:1/1", "B:1/1", "C:0/1"],
                    "vars": {"valid": "2/3"},
                    "line": 12,
                    "desc": "右指针扩到 R=3('B')，已凑齐 A、B，仍缺 C",
                },
                {
                    "items": ["A", "D", "O", "B", "E", "C", "B", "A"],
                    "pointers": {"L": 0, "R": 5},
                    "highlight": [5],
                    "done": [],
                    "window": [0, 5],
                    "auxTitle": "达标计数",
                    "auxItems": ["A:1/1", "B:1/1", "C:1/1"],
                    "vars": {"valid": "3/3", "best": "ADOBEC(6)"},
                    "line": 16,
                    "desc": "R=5 纳入 'C'，首次满足 valid==3，记录窗口 'ADOBEC'(长度 6)",
                },
                {
                    "items": ["A", "D", "O", "B", "E", "C", "B", "A"],
                    "pointers": {"L": 1, "R": 5},
                    "highlight": [0],
                    "done": [0],
                    "window": [1, 5],
                    "auxTitle": "达标计数",
                    "auxItems": ["A:0/1", "B:1/1", "C:1/1"],
                    "vars": {"valid": "2/3", "out": "A"},
                    "line": 21,
                    "desc": "左移踢出 'A' 后 valid 降为 2，停止收缩继续右移 R",
                },
                {
                    "items": ["A", "D", "O", "B", "E", "C", "B", "A"],
                    "pointers": {"L": 1, "R": 7},
                    "highlight": [7],
                    "done": [0],
                    "window": [1, 7],
                    "auxTitle": "达标计数",
                    "auxItems": ["A:1/1", "B:2/1", "C:1/1"],
                    "vars": {"valid": "3/3"},
                    "line": 13,
                    "desc": "R 扫过 'B' 到 R=7('A') 再次集齐 A、B、C，进入左收缩",
                },
                {
                    "items": ["A", "D", "O", "B", "E", "C", "B", "A"],
                    "pointers": {"L": 5, "R": 7},
                    "highlight": [5, 6, 7],
                    "done": [0, 1, 2, 3, 4],
                    "window": [5, 7],
                    "auxTitle": "最优窗口",
                    "auxItems": ["C", "B", "A"],
                    "vars": {"best": "CBA(3)"},
                    "line": 23,
                    "desc": "L 一路踢掉 D,O,B,E 缩至 [5..7]='CBA'（长度 3），返回 'CBA'",
                },
            ],
        },
    },
    "W10-31 下一个排列": {
        "lc": "LC 31",
        "title": "下一个排列",
        "difficulty": "中等",
        "pattern": "字典序三步法（找降序拐点 + 换最小较大值 + 翻转后缀）",
        "intuition": "要让字典序增加幅度最小，从右往左找第一个变小的拐点 i（nums[i] < nums[i+1]），从右侧降序段里挑最小的大于 nums[i] 的数与之交换，再把 i 后面降序段反转成升序。",
        "complexity": {"time": "O(N)", "space": "O(1)"},
        "code": """\
def next_permutation(nums: list[int]) -> None:
    n = len(nums)
    i = n - 2
    while i >= 0 and nums[i] >= nums[i + 1]:
        i -= 1
    if i >= 0:
        j = n - 1
        while nums[j] <= nums[i]:
            j -= 1
        nums[i], nums[j] = nums[j], nums[i]
    left, right = i + 1, n - 1
    while left < right:
        nums[left], nums[right] = nums[right], nums[left]
        left += 1
        right -= 1""",
        "lineNotes": [
            {"line": 4, "text": "从右向左跳过非降后缀，寻找首个严格上升对的左端拐点 i"},
            {"line": 8, "text": "因右侧单调递减，从右往左首个严格大于 nums[i] 的 nums[j] 就是最小较大值"},
            {"line": 10, "text": "交换后 i 右侧依然严格保持非递增顺序"},
            {"line": 11, "text": "双指针原地反转 i+1..n-1 为升序；若原数组全降序(i=-1)则整体反转为最小排列"},
        ],
        "pitfalls": [
            "两个 while 里的等号漏写（写成 > 和 <）：遇到重复数字如 [1, 5, 1] 会把相同值互换导致结果不变。",
            "第三步用 sort() 排序后缀会多出 O(N log N) 开销，其实后缀已有序只需 O(N) 双指针反转。",
        ],
        "anim": {
            "kind": "array_ptr",
            "title": "nums = [1, 3, 5, 4, 2] 求下一个字典序排列",
            "steps": [
                {
                    "items": [1, 3, 5, 4, 2],
                    "pointers": {"i": 1},
                    "highlight": [1, 2],
                    "done": [],
                    "vars": {"pivot": "i=1 (3 < 5)"},
                    "line": 5,
                    "desc": "从右向左跳过降序后缀 [5,4,2]，找到拐点 i=1（值 3 < 5）",
                },
                {
                    "items": [1, 3, 5, 4, 2],
                    "pointers": {"i": 1, "j": 3},
                    "highlight": [1, 3],
                    "done": [],
                    "vars": {"nums[j]": 4, "cond": "4 > 3"},
                    "line": 9,
                    "desc": "从右往左找首个 > 3 的数：跳过 2，锁定 j=3（值 4）",
                },
                {
                    "items": [1, 4, 5, 3, 2],
                    "pointers": {"i": 1, "j": 3},
                    "highlight": [1, 3],
                    "done": [0, 1],
                    "vars": {"swap": "3 <-> 4"},
                    "line": 10,
                    "desc": "交换 nums[1] 与 nums[3] 得 [1, 4, 5, 3, 2]，后缀 [5,3,2] 仍降序",
                },
                {
                    "items": [1, 4, 2, 3, 5],
                    "pointers": {"L": 2, "R": 4},
                    "highlight": [2, 3, 4],
                    "done": [0, 1, 2, 3, 4],
                    "vars": {"result": "[1, 4, 2, 3, 5]"},
                    "line": 13,
                    "desc": "双指针翻转后缀 [5,3,2] 为最小升序 [2,3,5]，得到最终排列 [1,4,2,3,5]",
                },
            ],
        },
    },
    # =========================================================================
    # W11–W12: 限时模拟 / 白板口述 / 高频手撕复查 (3 items)
    # =========================================================================
    "W11-每周 2 次限时模拟：随机抽 2 道 Hot 100 中等题": {
        "lc": "限时演练",
        "title": "限时模拟：区间合并模板（Hot 100 高频中等题示范）",
        "difficulty": "演练",
        "pattern": "模拟面试节奏（20min/题）+ 排序贪心合并模板",
        "intuition": "限时模拟按“3 分钟审题定复杂度 -> 10 分钟写出主干 -> 5 分钟跑边界单测 -> 2 分钟口述时空”执行；以必考中等题 LC 56 合并区间为例，按左端点排序后只需线性扫描合并重叠右边界。",
        "complexity": {"time": "O(N log N)", "space": "O(log N)（排序栈）"},
        "code": """\
def merge_intervals(intervals: list[list[int]]) -> list[list[int]]:
    if not intervals:
        return []
    intervals.sort(key=lambda x: x[0])
    merged: list[list[int]] = [intervals[0][:]]
    for start, end in intervals[1:]:
        if start <= merged[-1][1]:
            if end > merged[-1][1]:
                merged[-1][1] = end
        else:
            merged.append([start, end])
    return merged""",
        "lineNotes": [
            {"line": 4, "text": "先按区间左端点升序排好，确保能合并的区间一定紧挨着出现"},
            {"line": 5, "text": "拷贝首区间放入结果栈，避免直接改写输入里的子列表"},
            {"line": 7, "text": "新区间起点 <= 栈顶终点即存在重叠（含端点相接），取右端点较大值合并"},
            {"line": 11, "text": "严格分离则独立开启一个新区间"},
        ],
        "pitfalls": [
            "限时压力下忘记考虑“完全包含”用例（如 [1, 6] 和 [2, 3]），直接赋值 merged[-1][1] = end 会把右边界缩坏。",
            "模拟时只追求 AC 而不主动构造空输入、单元素、端点相接 [1,2]+[2,3] 三类边界用例自测。",
        ],
        "anim": {
            "kind": "array_ptr",
            "title": "模拟演练示例：intervals = [[1,3],[2,6],[8,10],[15,18]]",
            "steps": [
                {
                    "items": ["[1,3]", "[2,6]", "[8,10]", "[15,18]"],
                    "pointers": {"i": 0},
                    "highlight": [0],
                    "done": [0],
                    "auxTitle": "已合并 merged",
                    "auxItems": ["[1,3]"],
                    "vars": {"step": "1.排序并入首项"},
                    "line": 5,
                    "desc": "按左端点排序完毕，将首个区间 [1,3] 放入 merged",
                },
                {
                    "items": ["[1,3]", "[2,6]", "[8,10]", "[15,18]"],
                    "pointers": {"i": 1},
                    "highlight": [1],
                    "done": [0, 1],
                    "auxTitle": "已合并 merged",
                    "auxItems": ["[1,6]"],
                    "vars": {"overlap": "2 <= 3", "new_end": "max(3,6)=6"},
                    "line": 9,
                    "desc": "[2,6] 与栈顶 [1,3] 重叠，右边界扩张为 [1,6]",
                },
                {
                    "items": ["[1,3]", "[2,6]", "[8,10]", "[15,18]"],
                    "pointers": {"i": 2},
                    "highlight": [2],
                    "done": [0, 1, 2],
                    "auxTitle": "已合并 merged",
                    "auxItems": ["[1,6]", "[8,10]"],
                    "vars": {"overlap": "8 > 6 (分离)"},
                    "line": 11,
                    "desc": "[8,10] 与 [1,6] 无交集，直接追加新区间",
                },
                {
                    "items": ["[1,3]", "[2,6]", "[8,10]", "[15,18]"],
                    "pointers": {"i": 3},
                    "highlight": [3],
                    "done": [0, 1, 2, 3],
                    "auxTitle": "已合并 merged",
                    "auxItems": ["[1,6]", "[8,10]", "[15,18]"],
                    "vars": {"ans_cnt": 3, "time": "O(N log N)"},
                    "line": 12,
                    "desc": "[15,18] 分离追加，完成模拟并口述时间 O(N log N)、空间 O(log N)",
                },
            ],
        },
    },
    "W11-45 分钟内不用 IDE 补全完成并口述复杂度": {
        "lc": "白板演练",
        "title": "无补全白板手写：通用左闭右开二分边界模板（LC 34 示范）",
        "difficulty": "演练",
        "pattern": "白板零语法错 + 循环不变量驱动（左闭右开二分）",
        "intuition": "脱离 IDE 补全时最怕边界差一错（off-by-one）：只背一套“左闭右开 [lo, hi)”的 lower_bound 模板，所有查找首/末位置与旋转数组问题都能由同一套不变量一次写对。",
        "complexity": {"time": "O(log N)", "space": "O(1)"},
        "code": """\
def search_range(nums: list[int], target: int) -> list[int]:
    def lower_bound(x: int) -> int:
        lo, hi = 0, len(nums)
        while lo < hi:
            mid = lo + (hi - lo) // 2
            if nums[mid] < x:
                lo = mid + 1
            else:
                hi = mid
        return lo

    left = lower_bound(target)
    if left == len(nums) or nums[left] != target:
        return [-1, -1]
    right = lower_bound(target + 1) - 1
    return [left, right]""",
        "lineNotes": [
            {"line": 3, "text": "固定左闭右开 [0, len(nums))，循环条件永远是 lo < hi，退栈时 lo == hi"},
            {"line": 6, "text": "仅当 nums[mid] < x 时排除左半 [lo..mid]，否则把右界压到 mid 保留候选"},
            {"line": 13, "text": "白板必查边界：先判 left == len(nums) 再查 nums[left] != target 防越界"},
            {"line": 15, "text": "复用同一 helper 求 lower_bound(target + 1) - 1，省去手写第二套右边界模板"},
        ],
        "pitfalls": [
            "白板手写两套不同风格的二分（一套闭区间、一套开区间）极易把 hi = mid 和 hi = mid - 1 混用导致死循环。",
            "口述复杂度时忽略前提条件：必须先说明数组有序才能做到 O(log N) 时间与 O(1) 额外空间。",
        ],
        "anim": {
            "kind": "array_ptr",
            "title": "白板手写示例：nums = [5, 7, 7, 8, 8, 10], target = 8",
            "steps": [
                {
                    "items": [5, 7, 7, 8, 8, 10],
                    "pointers": {"lo": 0, "mid": 3},
                    "highlight": [3],
                    "done": [],
                    "window": [0, 5],
                    "vars": {"call": "lb(8)", "lo": 0, "hi": 6, "mid": 3},
                    "line": 9,
                    "desc": "求左边界 lb(8)：nums[3]=8 >= 8，收缩右界 hi=3",
                },
                {
                    "items": [5, 7, 7, 8, 8, 10],
                    "pointers": {"lo": 0, "mid": 1, "hi": 3},
                    "highlight": [1],
                    "done": [0, 1],
                    "window": [0, 2],
                    "vars": {"call": "lb(8)", "lo": 2, "hi": 3},
                    "line": 7,
                    "desc": "mid=1 值 7 < 8 推左界 lo=2；接着 mid=2 值 7 < 8 推至 lo=hi=3",
                },
                {
                    "items": [5, 7, 7, 8, 8, 10],
                    "pointers": {"left": 3},
                    "highlight": [3],
                    "done": [3],
                    "vars": {"left": 3, "check": "nums[3]==8 命中"},
                    "line": 12,
                    "desc": "锁定左边界 left=3 且 nums[3]==8，转而求 lower_bound(9)",
                },
                {
                    "items": [5, 7, 7, 8, 8, 10],
                    "pointers": {"left": 3, "right": 4},
                    "highlight": [3, 4],
                    "done": [3, 4],
                    "window": [3, 4],
                    "vars": {"lb(9)": 5, "right": "5-1=4", "ans": "[3,4]"},
                    "line": 16,
                    "desc": "lb(9) 收敛到下标 5（值 10），right=5-1=4，返回区间 [3, 4]",
                },
            ],
        },
    },
    "W12-重点手撕清单复查：LRU、反转链表/K 组反转、快排/归并、三数之和、无重复最长子串、岛屿数量、课程表、最近公共祖先、零钱兑换、合并区间": {
        "lc": "手撕清单",
        "title": "高频手撕总复查：随机化原地快速排序模板（10 大必撕代表）",
        "difficulty": "演练",
        "pattern": "随机 Pivot + 原地分区（附 10 大必撕总检）",
        "intuition": "冲刺复查要把 10 道必考手撕题做到 5 分钟内肌肉记忆写出；以面试最爱考手写的随机化快排为例，随机选轴避开有序退化，单指针 store 把小于基准的元素原地归到左侧。",
        "complexity": {"time": "期望 O(N log N)（最坏 O(N^2)）", "space": "O(log N)"},
        "code": """\
import random

def quick_sort(nums: list[int]) -> list[int]:
    def sort(lo: int, hi: int) -> None:
        if lo >= hi:
            return
        p = random.randint(lo, hi)
        nums[p], nums[hi] = nums[hi], nums[p]
        pivot = nums[hi]
        store = lo
        for i in range(lo, hi):
            if nums[i] < pivot:
                nums[store], nums[i] = nums[i], nums[store]
                store += 1
        nums[store], nums[hi] = nums[hi], nums[store]
        sort(lo, store - 1)
        sort(store + 1, hi)

    sort(0, len(nums) - 1)
    return nums""",
        "lineNotes": [
            {"line": 7, "text": "随机选主元换到区间末尾，防止遇到已有序数组时退化成 O(N^2)"},
            {"line": 10, "text": "不变量：遍历过程中 [lo..store-1] 始终严格小于 pivot"},
            {"line": 15, "text": "把末尾 pivot 换回最终定型位置 store，此后它不再参与递归"},
            {"line": 16, "text": "分治递归左右两段；若含大量重复值可升级三路快排（< / == / >）"},
        ],
        "pitfalls": [
            "未随机化 pivot 直接取 nums[hi] 或 nums[lo]，在有序/逆序测试集上直接超时或栈溢出。",
            "10 大手撕清单复查时切忌只背代码不练口述：每题都要能脱口说出核心不变量、最坏复杂度和至少 2 个边界用例。",
        ],
        "anim": {
            "kind": "array_ptr",
            "title": "手撕快排分区示例：nums = [3, 5, 1, 4, 2]（选 pivot = 2）",
            "steps": [
                {
                    "items": [3, 5, 1, 4, 2],
                    "pointers": {"store": 0, "i": 0, "hi": 4},
                    "highlight": [4],
                    "done": [],
                    "vars": {"pivot": 2, "store": 0},
                    "line": 9,
                    "desc": "选定 pivot=2 置于末尾 hi=4，准备从 lo=0 开始分区",
                },
                {
                    "items": [3, 5, 1, 4, 2],
                    "pointers": {"store": 0, "i": 2, "hi": 4},
                    "highlight": [2],
                    "done": [],
                    "vars": {"nums[2]": 1, "cond": "1 < 2"},
                    "line": 12,
                    "desc": "i=0(3)、i=1(5) 均 >=2 跳过；到 i=2 发现 1 < 2 触发交换",
                },
                {
                    "items": [1, 5, 3, 4, 2],
                    "pointers": {"store": 1, "i": 3, "hi": 4},
                    "highlight": [0],
                    "done": [0],
                    "vars": {"swap": "nums[0]<->nums[2]", "store": 1},
                    "line": 14,
                    "desc": "将 1 换到 store=0 并令 store=1；i=3(4) >= 2 跳过，循环结束",
                },
                {
                    "items": [1, 2, 3, 4, 5],
                    "pointers": {"store": 1},
                    "highlight": [1],
                    "done": [0, 1],
                    "vars": {"pivot_pos": 1, "left": "[1]", "right": "[3,4,5]"},
                    "line": 15,
                    "desc": "将 pivot=2 换到 store=1 定型（左侧全 <2，右侧全 >=2），再递归排序右侧得 [1,2,3,4,5]",
                },
            ],
        },
    },
}
