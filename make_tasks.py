"""Sinh tasks/t006..t025 từ danh sách bên dưới.

Mỗi đề: id, entry, prompt, reference, và danh sách args cho các test.
Đáp án `expected` được TÍNH TỪ LỜI GIẢI THAM CHIẾU (reference là sự thật của đề).
=> Khi sửa đề, sửa reference + prompt cho khớp rồi chạy lại: python make_tasks.py && python check_tasks.py
t001..t005 viết tay, script này không đụng tới.
"""
import json
import os
import sys

# Ép đầu ra UTF-8: console Windows mặc định (cp1252/cp437) không in được tiếng Việt, khiến script sập ở dòng print đầu tiên.
for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:
        pass

SPEC = []

# Nhãn nhóm (chủ quan): text | math | parsing | data-structure | graph. Mỗi đề có 1 nhãn, hoặc 2 nhãn theo quy tắc:
# đầu vào là chuỗi cần parse VÀ đầu ra là một số được tính ra từ đó => [parsing, math] (t005, t010, t023, t029).
CATEGORIES = {'t001': ['text'], 't002': ['text'], 't003': ['data-structure'], 't004': ['data-structure'], 't005': ['parsing', 'math'], 't006': ['text'], 't007': ['math'], 't008': ['data-structure'], 't009': ['data-structure'], 't010': ['math', 'parsing'], 't011': ['text'], 't012': ['data-structure'], 't013': ['text'], 't014': ['text'], 't015': ['text'], 't016': ['math'], 't017': ['data-structure'], 't018': ['data-structure'], 't019': ['data-structure'], 't020': ['parsing'], 't021': ['text'], 't022': ['graph'], 't023': ['parsing', 'math'], 't024': ['data-structure'], 't025': ['math'], 't026': ['math'], 't027': ['parsing'], 't028': ['text'], 't029': ['parsing', 'math'], 't030': ['parsing'], 't031': ['math'], 't032': ['text'], 't033': ['graph'], 't034': ['data-structure'], 't035': ['math']}


def add(name, entry, prompt, reference, args_list):
    SPEC.append((name, entry, prompt, reference, args_list))


add("is_palindrome", "is_palindrome",
    "Write a Python function `is_palindrome(s)` that returns True if string `s` reads the same forwards and backwards, considering only letters and digits and ignoring case. An empty string is a palindrome.\n\nExamples:\nis_palindrome(\"A man, a plan, a canal: Panama\") == True\nis_palindrome(\"hello\") == False",
    "def is_palindrome(s):\n    t = [c.lower() for c in s if c.isalnum()]\n    return t == t[::-1]\n",
    [["A man, a plan, a canal: Panama"], ["hello"], [""], ["a"], ["No 'x' in Nixon"], ["ab"], ["0P"], [".,"]])

add("fizzbuzz_list", "fizzbuzz_list",
    "Write a Python function `fizzbuzz_list(n)` that returns a list of strings for the numbers 1..n: \"Fizz\" for multiples of 3, \"Buzz\" for multiples of 5, \"FizzBuzz\" for multiples of both, otherwise the number as a string. n = 0 gives an empty list.\n\nExamples:\nfizzbuzz_list(5) == [\"1\", \"2\", \"Fizz\", \"4\", \"Buzz\"]\nfizzbuzz_list(0) == []",
    "def fizzbuzz_list(n):\n    out = []\n    for i in range(1, n + 1):\n        if i % 15 == 0: out.append('FizzBuzz')\n        elif i % 3 == 0: out.append('Fizz')\n        elif i % 5 == 0: out.append('Buzz')\n        else: out.append(str(i))\n    return out\n",
    [[5], [0], [1], [15], [16], [30]])

add("flatten", "flatten",
    "Write a Python function `flatten(lst)` that takes an arbitrarily nested list of integers and returns a single flat list with the integers in their original left-to-right order.\n\nExamples:\nflatten([1, [2, [3, 4]], 5]) == [1, 2, 3, 4, 5]\nflatten([]) == []",
    "def flatten(lst):\n    out = []\n    for x in lst:\n        if isinstance(x, list): out.extend(flatten(x))\n        else: out.append(x)\n    return out\n",
    [[[1, [2, [3, 4]], 5]], [[]], [[[], [[]]]], [[1, 2, 3]], [[[[[7]]]]], [[0, [-1, [-2]], 3]]])

add("two_sum", "two_sum",
    "Write a Python function `two_sum(nums, target)` that returns [i, j] with i < j such that nums[i] + nums[j] == target. If several pairs work, return the one with the smallest i, and for that i the smallest j. If no pair exists, return an empty list.\n\nExamples:\ntwo_sum([2, 7, 11, 15], 9) == [0, 1]\ntwo_sum([1, 2], 10) == []",
    "def two_sum(nums, target):\n    for i in range(len(nums)):\n        for j in range(i + 1, len(nums)):\n            if nums[i] + nums[j] == target:\n                return [i, j]\n    return []\n",
    [[[2, 7, 11, 15], 9], [[1, 2], 10], [[3, 3], 6], [[], 0], [[1, 5, 5, 1], 6], [[-1, -2, -3], -5], [[0, 4, 3, 0], 0]])

add("roman_to_int", "roman_to_int",
    "Write a Python function `roman_to_int(s)` that converts a valid Roman numeral (I, V, X, L, C, D, M, with subtractive forms like IV and IX) to an integer.\n\nExamples:\nroman_to_int(\"III\") == 3\nroman_to_int(\"MCMXCIV\") == 1994",
    "def roman_to_int(s):\n    v = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100, 'D': 500, 'M': 1000}\n    t = 0\n    for i, c in enumerate(s):\n        if i + 1 < len(s) and v[c] < v[s[i + 1]]: t -= v[c]\n        else: t += v[c]\n    return t\n",
    [["III"], ["MCMXCIV"], ["IV"], ["IX"], ["LVIII"], ["XL"], ["CDXLIV"], ["MMXXIV"]])

add("caesar_shift", "caesar_shift",
    "Write a Python function `caesar_shift(s, k)` that shifts every English letter in `s` forward by `k` positions in the alphabet, wrapping around (z -> a). Case is preserved, non-letters are unchanged. `k` may be negative or larger than 26.\n\nExamples:\ncaesar_shift(\"abc\", 1) == \"bcd\"\ncaesar_shift(\"Hello, World!\", 3) == \"Khoor, Zruog!\"",
    "def caesar_shift(s, k):\n    out = []\n    for c in s:\n        if 'a' <= c <= 'z': out.append(chr((ord(c) - 97 + k) % 26 + 97))\n        elif 'A' <= c <= 'Z': out.append(chr((ord(c) - 65 + k) % 26 + 65))\n        else: out.append(c)\n    return ''.join(out)\n",
    [["abc", 1], ["Hello, World!", 3], ["xyz", 3], ["abc", -1], ["abc", 27], ["Zz", 1], ["", 5], ["a1 b2", -30]])

add("group_anagrams", "group_anagrams",
    "Write a Python function `group_anagrams(words)` that groups words that are anagrams of each other. Return a list of groups; words inside each group are sorted alphabetically, and the groups are ordered alphabetically by their first word.\n\nExample:\ngroup_anagrams([\"eat\", \"tea\", \"tan\", \"ate\", \"nat\", \"bat\"]) == [[\"ate\", \"eat\", \"tea\"], [\"bat\"], [\"nat\", \"tan\"]]\ngroup_anagrams([]) == []",
    "def group_anagrams(words):\n    d = {}\n    for w in words:\n        d.setdefault(''.join(sorted(w)), []).append(w)\n    return sorted(sorted(g) for g in d.values())\n",
    [[["eat", "tea", "tan", "ate", "nat", "bat"]], [[]], [["a"]], [["ab", "ba", "abc", "cab", "bca", "x"]], [["listen", "silent", "enlist", "google", "gogole"]], [["", ""]]])

add("longest_common_prefix", "longest_common_prefix",
    "Write a Python function `longest_common_prefix(strs)` that returns the longest string that is a prefix of every string in the list `strs`. It returns an empty string if there is none or the list is empty.\n\nExamples:\nlongest_common_prefix([\"flower\", \"flow\", \"flight\"]) == \"fl\"\nlongest_common_prefix([\"dog\", \"car\"]) == \"\"",
    "import os\n\ndef longest_common_prefix(strs):\n    return os.path.commonprefix(strs)\n",
    [[["flower", "flow", "flight"]], [["dog", "car"]], [[]], [["alone"]], [["abc", "abc", "abc"]], [["", "abc"]], [["ab", "abc"]]])

add("rle_encode", "rle_encode",
    "Write a Python function `rle_encode(s)` that run-length encodes string `s`: each run of the same character becomes the character followed by the run length (even when the length is 1). `s` contains no digits. An empty string gives an empty string.\n\nExamples:\nrle_encode(\"aaabcc\") == \"a3b1c2\"\nrle_encode(\"\") == \"\"",
    "from itertools import groupby\n\ndef rle_encode(s):\n    return ''.join(c + str(len(list(g))) for c, g in groupby(s))\n",
    [["aaabcc"], [""], ["a"], ["abc"], ["zzzzzzzzzzzz"], ["aabbaa"], ["xyyx"]])

add("rle_decode", "rle_decode",
    "Write a Python function `rle_decode(s)` that reverses run-length encoding: the input is made of pairs <character><count>, where the count is a decimal number that may have several digits and the character is never a digit. An empty string gives an empty string.\n\nExamples:\nrle_decode(\"a3b1c2\") == \"aaabcc\"\nrle_decode(\"x10\") == \"xxxxxxxxxx\"",
    "import re\n\ndef rle_decode(s):\n    return ''.join(c * int(n) for c, n in re.findall(r'(\\D)(\\d+)', s))\n",
    [["a3b1c2"], ["x10"], [""], ["a1"], ["a2b2a2"], ["z12y3"], ["q0w1"]])

add("max_subarray_sum", "max_subarray_sum",
    "Write a Python function `max_subarray_sum(nums)` that returns the largest sum of any non-empty contiguous subarray of the list of integers `nums`. For an empty list return 0.\n\nExamples:\nmax_subarray_sum([-2, 1, -3, 4, -1, 2, 1, -5, 4]) == 6\nmax_subarray_sum([-3, -1, -2]) == -1",
    "def max_subarray_sum(nums):\n    if not nums: return 0\n    best = cur = nums[0]\n    for x in nums[1:]:\n        cur = max(x, cur + x)\n        best = max(best, cur)\n    return best\n",
    [[[-2, 1, -3, 4, -1, 2, 1, -5, 4]], [[-3, -1, -2]], [[]], [[5]], [[1, 2, 3]], [[-1, 5, -1, 5, -10, 3]], [[0, 0, 0]]])

add("binary_search", "binary_search",
    "Write a Python function `binary_search(nums, target)` for a list `nums` sorted in non-decreasing order. Return the index of the FIRST (leftmost) occurrence of `target`, or -1 if it is not present.\n\nExamples:\nbinary_search([1, 3, 5, 7], 5) == 2\nbinary_search([1, 2, 2, 2, 3], 2) == 1",
    "import bisect\n\ndef binary_search(nums, target):\n    i = bisect.bisect_left(nums, target)\n    return i if i < len(nums) and nums[i] == target else -1\n",
    [[[1, 3, 5, 7], 5], [[1, 2, 2, 2, 3], 2], [[], 1], [[4], 4], [[4], 5], [[1, 2, 3], 0], [[1, 2, 3], 4], [[2, 2, 2, 2], 2]])

add("matrix_transpose", "matrix_transpose",
    "Write a Python function `matrix_transpose(m)` that returns the transpose of a rectangular matrix given as a list of rows (a list of lists). An empty matrix gives an empty list.\n\nExamples:\nmatrix_transpose([[1, 2, 3], [4, 5, 6]]) == [[1, 4], [2, 5], [3, 6]]\nmatrix_transpose([]) == []",
    "def matrix_transpose(m):\n    return [list(r) for r in zip(*m)]\n",
    [[[[1, 2, 3], [4, 5, 6]]], [[]], [[[1]]], [[[1, 2], [3, 4]]], [[[1], [2], [3]]], [[[1, 2, 3]]]])

add("top_k_frequent", "top_k_frequent",
    "Write a Python function `top_k_frequent(nums, k)` that returns the `k` most frequent integers in `nums`, ordered by frequency (highest first); ties are broken by the smaller integer first. If there are fewer than k distinct values, return all of them.\n\nExamples:\ntop_k_frequent([1, 1, 1, 2, 2, 3], 2) == [1, 2]\ntop_k_frequent([4, 4, 5, 5], 1) == [4]",
    "from collections import Counter\n\ndef top_k_frequent(nums, k):\n    c = Counter(nums)\n    return [x for x, _ in sorted(c.items(), key=lambda p: (-p[1], p[0]))[:k]]\n",
    [[[1, 1, 1, 2, 2, 3], 2], [[4, 4, 5, 5], 1], [[], 3], [[7], 5], [[3, 1, 2], 2], [[-1, -1, 2, 2, 0], 2], [[5, 5, 5, 1, 1, 2], 3], [[5, 3, 5, 3, 1], 2]])

add("valid_ipv4", "valid_ipv4",
    "Write a Python function `valid_ipv4(s)` that returns True if `s` is a valid IPv4 address: exactly four parts separated by dots, each part a decimal number from 0 to 255 written with digits only and without leading zeros (\"0\" itself is fine).\n\nExamples:\nvalid_ipv4(\"192.168.1.1\") == True\nvalid_ipv4(\"256.1.1.1\") == False",
    "def valid_ipv4(s):\n    p = s.split('.')\n    if len(p) != 4: return False\n    for x in p:\n        if not x.isdigit() or not x.isascii(): return False\n        if len(x) > 1 and x[0] == '0': return False\n        if int(x) > 255: return False\n    return True\n",
    [["192.168.1.1"], ["256.1.1.1"], ["0.0.0.0"], ["1.2.3"], ["1.2.3.4.5"], ["01.2.3.4"], ["1.2.3.a"], [""], ["255.255.255.255"], ["1..2.3"], ["-1.2.3.4"]])

add("to_snake_case", "to_snake_case",
    "Write a Python function `to_snake_case(s)` that converts a camelCase or PascalCase identifier to snake_case (all lowercase, words separated by `_`). A run of capital letters is one word, except that its last capital starts a new word when followed by a lowercase letter. Digits stay attached to the word before them. A string that is already snake_case is returned unchanged.\n\nExamples:\nto_snake_case(\"camelCase\") == \"camel_case\"\nto_snake_case(\"HTTPServer\") == \"http_server\"",
    "import re\n\ndef to_snake_case(s):\n    return re.sub(r'(?<=[a-z0-9])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])', '_', s).lower()\n",
    [["camelCase"], ["HTTPServer"], ["getHTTPResponseCode"], ["already_snake"], ["simple"], ["parseXML2"], ["PascalCaseName"], [""], ["a"], ["ABC"]])

add("count_islands", "count_islands",
    "Write a Python function `count_islands(grid)` where `grid` is a list of equal-length strings made of '1' (land) and '0' (water). Return the number of islands: groups of land cells connected horizontally or vertically (not diagonally). An empty grid has 0 islands.\n\nExamples:\ncount_islands([\"110\", \"010\", \"001\"]) == 2\ncount_islands([]) == 0",
    "def count_islands(grid):\n    if not grid: return 0\n    h, w = len(grid), len(grid[0])\n    seen = set()\n    n = 0\n    for i in range(h):\n        for j in range(w):\n            if grid[i][j] == '1' and (i, j) not in seen:\n                n += 1\n                stack = [(i, j)]\n                seen.add((i, j))\n                while stack:\n                    a, b = stack.pop()\n                    for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1)):\n                        x, y = a + da, b + db\n                        if 0 <= x < h and 0 <= y < w and grid[x][y] == '1' and (x, y) not in seen:\n                            seen.add((x, y)); stack.append((x, y))\n    return n\n",
    [[["110", "010", "001"]], [[]], [["000"]], [["111", "111"]], [["101", "010", "101"]], [["1"]], [["11011", "11011", "00100", "00011"]]])

add("evaluate_rpn", "evaluate_rpn",
    "Write a Python function `evaluate_rpn(tokens)` that evaluates an arithmetic expression in Reverse Polish Notation. `tokens` is a list of strings: integers (possibly negative, like \"-3\") and the operators \"+\", \"-\", \"*\", \"/\". Division of integers truncates toward zero. Return an int. The expression is always valid.\n\nExamples:\nevaluate_rpn([\"2\", \"1\", \"+\", \"3\", \"*\"]) == 9\nevaluate_rpn([\"7\", \"-2\", \"/\"]) == -3",
    "def evaluate_rpn(tokens):\n    st = []\n    for t in tokens:\n        if t in ('+', '-', '*', '/'):\n            b, a = st.pop(), st.pop()\n            if t == '+': st.append(a + b)\n            elif t == '-': st.append(a - b)\n            elif t == '*': st.append(a * b)\n            else: st.append(int(a / b))\n        else:\n            st.append(int(t))\n    return st[0]\n",
    [[["2", "1", "+", "3", "*"]], [["7", "-2", "/"]], [["4", "13", "5", "/", "+"]], [["5"]], [["-3"]], [["10", "6", "9", "3", "+", "-11", "*", "/", "*", "17", "+", "5", "+"]], [["3", "4", "-"]], [["-7", "2", "/"]]])

add("spiral_order", "spiral_order",
    "Write a Python function `spiral_order(m)` that returns all elements of a rectangular matrix (list of rows) in clockwise spiral order, starting at the top-left corner. An empty matrix gives an empty list.\n\nExamples:\nspiral_order([[1, 2, 3], [4, 5, 6], [7, 8, 9]]) == [1, 2, 3, 6, 9, 8, 7, 4, 5]\nspiral_order([[1, 2], [3, 4]]) == [1, 2, 4, 3]",
    "def spiral_order(m):\n    out = []\n    m = [list(r) for r in m]\n    while m:\n        out += m.pop(0)\n        m = [list(r) for r in zip(*m)][::-1]\n    return out\n",
    [[[[1, 2, 3], [4, 5, 6], [7, 8, 9]]], [[[1, 2], [3, 4]]], [[]], [[[1]]], [[[1, 2, 3, 4]]], [[[1], [2], [3]]], [[[1, 2, 3], [4, 5, 6]]], [[[1, 2], [3, 4], [5, 6], [7, 8]]]])

add("is_leap_year", "is_leap_year",
    "Write a Python function `is_leap_year(y)` that returns True if year `y` (a positive integer) is a leap year in the Gregorian calendar: divisible by 4, except years divisible by 100 are not leap unless they are also divisible by 400.\n\nExamples:\nis_leap_year(2024) == True\nis_leap_year(1900) == False",
    "def is_leap_year(y):\n    return y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)\n",
    [[2024], [1900], [2000], [2023], [1], [4], [2100], [1600]])


# ---------------- Nhóm KHÓ (t026..t035): luật chi tiết, nhiều ca biên ----------------

add("round_half_up", "round_half_up", r'''Write a Python function `round_half_up(x, n)` that rounds the number `x` to `n` decimal places (n >= 0) using "round half away from zero": a tie goes to the larger magnitude. Treat `x` as the exact decimal number you see when it is printed (so 2.675 is exactly 2.675, not the binary float value). Return a float.

Examples:
round_half_up(2.5, 0) == 3.0
round_half_up(-2.5, 0) == -3.0''',
    r'''from decimal import Decimal, ROUND_HALF_UP

def round_half_up(x, n):
    q = Decimal(1).scaleb(-n)
    return float(Decimal(repr(x)).quantize(q, rounding=ROUND_HALF_UP))
''',
    [[2.675, 2], [2.5, 0], [-2.5, 0], [0.125, 2], [1.005, 2], [-1.005, 2], [3.14159, 3], [10, 2], [0.5, 0], [-0.5, 0], [1.45, 1], [2.0, 3], [1.0049, 2], [2.6749, 2], [0.12499, 2], [1.4999, 0], [-1.0049, 2]])

add("parse_csv_line", "parse_csv_line", r'''Write a Python function `parse_csv_line(line)` that splits one CSV line into a list of field strings. Fields are separated by commas. A field may be wrapped in double quotes; inside a quoted field, commas are ordinary characters and a doubled quote ("") stands for one literal quote. The surrounding quotes are removed. Do NOT strip whitespace. An empty line gives [""] (one empty field).

Examples:
parse_csv_line('a,b,c') == ['a', 'b', 'c']
parse_csv_line('"a,b",c') == ['a,b', 'c']''',
    r'''def parse_csv_line(line):
    out, cur, inq, i = [], [], False, 0
    while i < len(line):
        c = line[i]
        if inq:
            if c == '"':
                if i + 1 < len(line) and line[i + 1] == '"':
                    cur.append('"'); i += 1
                else:
                    inq = False
            else:
                cur.append(c)
        else:
            if c == '"': inq = True
            elif c == ',': out.append(''.join(cur)); cur = []
            else: cur.append(c)
        i += 1
    out.append(''.join(cur))
    return out
''',
    [['a,b,c'], ['"a,b",c'], ['"say ""hi""",x'], [''], [',,'], ['"",a'], [' a , b '], ['"a""b"'], ['"x,y,z"'], ['a,"b,c",d,"e ""f"" g"'], ['a.b,c:d'], ['"x:y, z.",w'], ['1.5,2:30,"a;b"']])

add("wrap_text", "wrap_text", r'''Write a Python function `wrap_text(text, width)` that wraps `text` greedily into lines of at most `width` characters. Split `text` on any whitespace into words; put as many words as fit on each line, joined by a single space. A word longer than `width` is placed on a line by itself and is NOT broken. Return the list of lines (no trailing spaces). Empty or whitespace-only text gives [].

Examples:
wrap_text("the quick brown fox", 10) == ["the quick", "brown fox"]
wrap_text("", 5) == []''',
    r'''def wrap_text(text, width):
    lines, cur = [], ''
    for w in text.split():
        if not cur:
            cur = w
        elif len(cur) + 1 + len(w) <= width:
            cur += ' ' + w
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines
''',
    [["the quick brown fox", 10], ["", 5], ["   ", 5], ["a b c d e", 3], ["extraordinarily long word", 5], ["one two", 7], ["one two", 6], ["aaa  bbb\tccc\nddd", 7], ["x", 1], ["ab cd ef", 5]])

add("eval_expr", "eval_expr", r'''Write a Python function `eval_expr(s)` that evaluates an arithmetic expression string and returns a float. Supported: non-negative numbers (integers or decimals like 1.5), the binary operators + - * / with the usual precedence (* and / before + and -) and left-to-right associativity, parentheses, spaces anywhere, and unary minus/plus (for example "-3", "--3", "-(1+2)", "2*-3"). `/` is true division. The expression is always valid and never divides by zero.

Examples:
eval_expr("1+2*3") == 7.0
eval_expr("-(1+2)") == -3.0''',
    r'''import re

def eval_expr(s):
    toks = re.findall(r'\d+\.?\d*|\.\d+|[()+\-*/]', s)
    pos = [0]
    def peek():
        return toks[pos[0]] if pos[0] < len(toks) else None
    def nxt():
        t = toks[pos[0]]; pos[0] += 1; return t
    def expr():
        v = term()
        while peek() in ('+', '-'):
            op = nxt(); r = term()
            v = v + r if op == '+' else v - r
        return v
    def term():
        v = factor()
        while peek() in ('*', '/'):
            op = nxt(); r = factor()
            v = v * r if op == '*' else v / r
        return v
    def factor():
        t = nxt()
        if t == '-': return -factor()
        if t == '+': return factor()
        if t == '(':
            v = expr(); nxt(); return v
        return float(t)
    return expr()
''',
    [["1+2*3"], ["(1+2)*3"], ["-2*-3"], ["10/4"], ["2*(3+4)-5/(1+1)"], [" 7 "], ["--3"], ["1-2-3"], ["8/2/2"], ["-(1+2)"], ["2*3+4*5"], ["1.5*2"], ["2*-3"]])

add("version_compare", "version_compare", r'''Write a Python function `version_compare(a, b)` that compares two version strings and returns -1 if a < b, 0 if equal, 1 if a > b. A version is dot-separated non-negative integers, optionally followed by "-" and a suffix (for example "1.2.3" or "1.0.0-rc1"). Rules: compare the numeric parts as INTEGERS (so "1.2.10" > "1.2.9" and "01" equals "1"); a missing part counts as 0 (so "1.0" equals "1.0.0"); if the numeric parts are equal, a version WITH a suffix is lower than one without; if both have suffixes, compare the suffixes as plain strings.

Examples:
version_compare("1.2.10", "1.2.9") == 1
version_compare("1.0", "1.0.0") == 0''',
    r'''def version_compare(a, b):
    def parse(v):
        main, _, pre = v.partition('-')
        return [int(x) for x in main.split('.')], pre
    na, pa = parse(a)
    nb, pb = parse(b)
    n = max(len(na), len(nb))
    na += [0] * (n - len(na))
    nb += [0] * (n - len(nb))
    if na != nb:
        return -1 if na < nb else 1
    if pa == pb:
        return 0
    if pa == '':
        return 1
    if pb == '':
        return -1
    return -1 if pa < pb else 1
''',
    [["1.2.10", "1.2.9"], ["1.0", "1.0.0"], ["1.0.0-rc", "1.0.0"], ["1.0.0-alpha", "1.0.0-beta"], ["2", "10"], ["1.0.1", "1.0"], ["0.1", "0.01"], ["1.0-rc", "1.0.0-rc"], ["1.0.0", "1.0.0-rc"], ["3.4.5", "3.4.5"], ["1.10", "1.9.9"]])

add("int_to_words", "int_to_words", r'''Write a Python function `int_to_words(n)` that spells out an integer 0 <= n <= 999,999,999 in English, all lowercase. Rules: words separated by single spaces; numbers from 21 to 99 that are not multiples of ten use a hyphen ("twenty-one", "ninety-nine"); do NOT use the word "and"; use "hundred", "thousand" and "million"; zero is "zero"; a scale word is omitted when its group is zero.

Examples:
int_to_words(123) == "one hundred twenty-three"
int_to_words(1000) == "one thousand"''',
    r'''def int_to_words(n):
    ones = ('zero one two three four five six seven eight nine ten eleven twelve '
            'thirteen fourteen fifteen sixteen seventeen eighteen nineteen').split()
    tens = '_ _ twenty thirty forty fifty sixty seventy eighty ninety'.split()
    def below1000(x):
        parts = []
        if x >= 100:
            parts.append(ones[x // 100] + ' hundred')
            x %= 100
        if x >= 20:
            t = tens[x // 10]
            x %= 10
            parts.append(t + ('-' + ones[x] if x else ''))
        elif x > 0:
            parts.append(ones[x])
        return ' '.join(parts)
    if n == 0:
        return 'zero'
    parts = []
    for div, name in ((10 ** 6, 'million'), (1000, 'thousand'), (1, '')):
        q = n // div
        n %= div
        if q:
            parts.append(below1000(q) + (' ' + name if name else ''))
    return ' '.join(parts)
''',
    [[0], [5], [13], [20], [21], [100], [101], [110], [999], [1000], [1001], [12345], [100000], [1000000], [1234567], [999999999], [40], [1010], [800000]])

add("min_window", "min_window", r'''Write a Python function `min_window(s, t)` that returns the shortest substring of `s` that contains every character of `t`, counting multiplicity (if `t` has two "a" the window needs at least two "a"). If several shortest windows exist return the leftmost one. If no window exists, or `t` is empty, return an empty string.

Examples:
min_window("ADOBECODEBANC", "ABC") == "BANC"
min_window("a", "aa") == ""''',
    r'''from collections import Counter

def min_window(s, t):
    if not t:
        return ''
    need = Counter(t)
    missing = len(t)
    best = (float('inf'), 0, 0)
    l = 0
    for r, c in enumerate(s):
        if need[c] > 0:
            missing -= 1
        need[c] -= 1
        if missing == 0:
            while need[s[l]] < 0:
                need[s[l]] += 1
                l += 1
            if r - l + 1 < best[0]:
                best = (r - l + 1, l, r + 1)
            need[s[l]] += 1
            missing += 1
            l += 1
    return s[best[1]:best[2]] if best[0] != float('inf') else ''
''',
    [["ADOBECODEBANC", "ABC"], ["a", "a"], ["a", "aa"], ["aa", "aa"], ["ab", "b"], ["abc", ""], ["cabwefgewcwaefgcf", "cae"], ["abcabc", "cba"], ["", "a"], ["aaflslflsldkalskaaa", "aaa"]])

add("topo_order", "topo_order", r'''Write a Python function `topo_order(n, edges)` for a directed graph with nodes 0..n-1. Each edge [a, b] means node a must come before node b. Return the topological order that is lexicographically smallest (whenever several nodes are available, always take the smallest number first). If the graph has a cycle, return an empty list. Duplicate edges are possible. n = 0 gives [].

Examples:
topo_order(3, [[2, 0], [1, 0]]) == [1, 2, 0]
topo_order(2, [[0, 1], [1, 0]]) == []''',
    r'''import heapq

def topo_order(n, edges):
    adj = [[] for _ in range(n)]
    indeg = [0] * n
    for a, b in edges:
        adj[a].append(b)
        indeg[b] += 1
    heap = [i for i in range(n) if indeg[i] == 0]
    heapq.heapify(heap)
    out = []
    while heap:
        x = heapq.heappop(heap)
        out.append(x)
        for y in adj[x]:
            indeg[y] -= 1
            if indeg[y] == 0:
                heapq.heappush(heap, y)
    return out if len(out) == n else []
''',
    [[3, [[2, 0], [1, 0]]], [2, [[0, 1], [1, 0]]], [0, []], [4, []], [4, [[3, 0], [0, 1], [2, 1]]], [3, [[0, 1], [0, 1], [1, 2]]], [5, [[4, 3], [3, 2], [2, 1], [1, 0]]], [3, [[0, 0]]], [6, [[5, 2], [5, 0], [4, 0], [4, 1], [2, 3], [3, 1]]]])

add("sort_records", "sort_records", r'''Write a Python function `sort_records(records, keys)`. `records` is a list of dicts. `keys` is a list of [field, direction] pairs where direction is "asc" or "desc"; sort by the first key, then break ties by the second key, and so on. A record that is missing the field, or has None as its value, always goes AFTER all records that have a value for that field, whatever the direction. Records that tie on every key keep their original relative order. Return a new list; do not modify the input.

Example:
sort_records([{"n": 2}, {"n": 1}, {}], [["n", "asc"]]) == [{"n": 1}, {"n": 2}, {}]
sort_records([{"n": 2}, {"n": 1}, {}], [["n", "desc"]]) == [{"n": 2}, {"n": 1}, {}]''',
    r'''def sort_records(records, keys):
    rs = list(records)
    for field, direction in reversed(keys):
        present = [r for r in rs if r.get(field) is not None]
        absent = [r for r in rs if r.get(field) is None]
        present.sort(key=lambda r: r[field], reverse=(direction == 'desc'))
        rs = present + absent
    return rs
''',
    [[[{"n": 2}, {"n": 1}, {}], [["n", "asc"]]],
     [[{"n": 2}, {"n": 1}, {}], [["n", "desc"]]],
     [[{"a": 1, "b": "x"}, {"a": 1, "b": "y"}, {"a": 0, "b": "z"}], [["a", "desc"], ["b", "desc"]]],
     [[{"a": 1, "b": "x"}, {"a": 1, "b": "y"}, {"a": 0, "b": "z"}], [["a", "asc"], ["b", "desc"]]],
     [[{"a": None, "i": 1}, {"a": 5, "i": 2}, {"a": None, "i": 3}, {"i": 4}], [["a", "asc"]]],
     [[{"a": None, "i": 1}, {"a": 5, "i": 2}, {"a": 3, "i": 3}, {"i": 4}], [["a", "desc"]]],
     [[], [["a", "asc"]]],
     [[{"i": 1}, {"i": 2}, {"i": 3}], []],
     [[{"k": 1, "i": 1}, {"k": 1, "i": 2}, {"k": 1, "i": 3}], [["k", "desc"]]],
     [[{"n": "b", "m": None}, {"n": "a", "m": 2}, {"n": "a", "m": 1}, {"n": "b", "m": 5}], [["n", "asc"], ["m", "desc"]]]])

add("compress_ranges", "compress_ranges", r'''Write a Python function `compress_ranges(nums)` that takes a list of integers (any order, duplicates possible) and returns a string describing the sorted distinct values. Each maximal run of consecutive integers of length 3 or more is written as "first-last"; shorter runs (one or two numbers) are written as separate numbers. Parts are joined with "," and no spaces. An empty list gives "". Negative numbers are written normally (a run from -5 to -3 is "-5--3").

Examples:
compress_ranges([1, 2, 3, 5, 7, 8]) == "1-3,5,7,8"
compress_ranges([]) == ""''',
    r'''def compress_ranges(nums):
    xs = sorted(set(nums))
    out, i = [], 0
    while i < len(xs):
        j = i
        while j + 1 < len(xs) and xs[j + 1] == xs[j] + 1:
            j += 1
        if j - i >= 2:
            out.append('%d-%d' % (xs[i], xs[j]))
        else:
            out.extend(str(x) for x in xs[i:j + 1])
        i = j + 1
    return ','.join(out)
''',
    [[[1, 2, 3, 5, 7, 8]], [[]], [[5]], [[3, 1, 2]], [[1, 1, 2, 2, 3]], [[-5, -4, -3]], [[-1, 0, 1, 2]], [[1, 2]], [[10, 8, 9, 20, 21, 30]], [[0, 2, 4]], [[1, 2, 3, 4, 5, 7, 9, 10, 11]]])


def run_ref(code, entry, args):
    ns = {}
    exec(code, ns)
    return ns[entry](*args)


def main():
    os.makedirs("tasks", exist_ok=True)
    for idx, (name, entry, prompt, ref, args_list) in enumerate(SPEC, start=6):
        tests = [{"args": a, "expected": run_ref(ref, entry, json.loads(json.dumps(a)))} for a in args_list]
        tid = "t%03d_%s" % (idx, name)
        with open("tasks/%s.json" % tid, "w", encoding="utf-8") as f:
            json.dump({"id": tid, "categories": CATEGORIES[tid[:4]], "entry_point": entry, "prompt": prompt, "tests": tests, "reference": ref},
                      f, ensure_ascii=False, indent=1)
            f.write("\n")
    print("đã sinh", len(SPEC), "đề")


if __name__ == "__main__":
    main()
