"""Original parameterized practice bank: 32 families x 10 variants.
Variants are explicitly labelled; this is not 320 distinct algorithms.
Reference functions stay on the server; candidate code runs only in Docker.
"""
from collections import Counter
import itertools


def max_run(a, k):
    best = run = 0
    for x in a:
        run = run + 1 if x >= k else 0
        best = max(best, run)
    return best


def stairs(n, k):
    dp = [1] + [0] * n
    for i in range(1, n + 1):
        dp[i] = sum(dp[max(0, i-k):i])
    return dp[n]


def change(n, k):
    dp = [1] + [0] * n
    for coin in (1, k):
        for i in range(coin, n+1):
            dp[i] += dp[i-coin]
    return dp[n]


def flood(grid, k):
    seen = set(); count = 0
    for i, row in enumerate(grid):
        for j, x in enumerate(row):
            if x < k or (i,j) in seen: continue
            count += 1; queue = [(i,j)]; seen.add((i,j))
            while queue:
                r,c = queue.pop()
                for nr,nc in ((r-1,c),(r+1,c),(r,c-1),(r,c+1)):
                    if 0 <= nr < len(grid) and 0 <= nc < len(row) and grid[nr][nc] >= k and (nr,nc) not in seen:
                        seen.add((nr,nc)); queue.append((nr,nc))
    return count


ARRAYS = [[], [0], [-3,-1,0,1,2,3,4,5,8,13], [4,4,4,4], list(range(15)), [12,-4,7,0,2,-9], [9,1,9,1,9,1]]
STRINGS = ['', 'abc', 'aabbccddeeff', 'placementpractice', 'zzzzaaaa', 'aeiouxyz', 'pythoninterview']
GRIDS = [[], [[0]], [[1,2,3],[4,5,6]], [[9,0,9],[0,9,0],[9,0,9]], [[12,12],[12,12]]]
# key, topic, difficulty, title, exact task, input fixtures, reference
FAMILIES = [
 ('count-threshold','Arrays','Easy','Threshold count','Return the number of integers in data greater than or equal to {k}.',ARRAYS,lambda a,k: sum(x>=k for x in a)),
 ('sum-threshold','Arrays','Easy','Filtered total','Return the sum of integers in data strictly greater than {k}. Empty sum is zero.',ARRAYS,lambda a,k: sum(x for x in a if x>k)),
 ('filter-multiples','Arrays','Easy','Divisible values','Return values divisible by {k}, preserving input order. Zero is divisible.',ARRAYS,lambda a,k: [x for x in a if x%k==0]),
 ('rotate','Arrays','Easy','Rotate right','Rotate data right by {k} positions, wrapping around. Return [] for empty input.',ARRAYS,lambda a,k: a[-(k%len(a)):] + a[:-(k%len(a))] if a and k%len(a) else a[:]),
 ('chunks','Arrays','Easy','Partition into chunks','Return consecutive chunks of at most {k} items. Preserve order; empty input gives [].',ARRAYS,lambda a,k:[a[i:i+k] for i in range(0,len(a),k)]),
 ('clamp','Arrays','Easy','Clamp magnitudes','Clamp each integer into the inclusive range [-{k}, {k}]. Return a new list in the same order.',ARRAYS,lambda a,k:[max(-k,min(k,x)) for x in a]),
 ('window-sum','Sliding window','Medium','Fixed window sums','Return sums of all contiguous windows of length {k}. Return [] if there are fewer items.',ARRAYS,lambda a,k:[sum(a[i:i+k]) for i in range(len(a)-k+1)]),
 ('window-max','Sliding window','Medium','Fixed window maxima','Return maxima of all contiguous windows of length {k}. Return [] if there are fewer items.',ARRAYS,lambda a,k:[max(a[i:i+k]) for i in range(len(a)-k+1)]),
 ('window-distinct','Sliding window','Medium','Distinct window counts','Return distinct-value counts for all contiguous windows of length {k}. Return [] if shorter.',ARRAYS,lambda a,k:[len(set(a[i:i+k])) for i in range(len(a)-k+1)]),
 ('subarray-sum','Hashing','Medium','Target subarray count','Count nonempty contiguous subarrays whose sum is {k}. Negative values are allowed.',ARRAYS,lambda a,k:sum(sum(a[i:j])==k for i in range(len(a)) for j in range(i+1,len(a)+1))),
 ('pair-count','Hashing','Medium','Target pair count','Count index pairs i < j such that data[i] + data[j] equals {k}. Count duplicate-value positions separately.',ARRAYS,lambda a,k:sum(x+y==k for x,y in itertools.combinations(a,2))),
 ('frequency','Hashing','Easy','Frequent values','Return sorted distinct integers occurring at least {k} times.',ARRAYS,lambda a,k:sorted(x for x,n in Counter(a).items() if n>=k)),
 ('run','Arrays','Medium','Threshold streak','Return the longest contiguous run of values greater than or equal to {k}; return zero if none.',ARRAYS,max_run),
 ('kth','Sorting and search','Easy','Ranked element','Return the {k}-th smallest element, counting duplicates; use one-based rank. Return None if too short.',ARRAYS,lambda a,k:sorted(a)[k-1] if len(a)>=k else None),
 ('topk','Sorting and search','Easy','Largest distinct values','Return up to {k} largest distinct values, in descending order.',ARRAYS,lambda a,k:sorted(set(a),reverse=True)[:k]),
 ('lower-bound','Sorting and search','Medium','Insertion index','Input data is sorted ascending. Return the first index whose value is at least {k}, or len(data) if none.',[sorted(a) for a in ARRAYS],lambda a,k:sum(x<k for x in a)),
 ('distance','Sorting and search','Medium','Closest values','Return up to {k} values closest to zero, ordered by (absolute value, value). Keep duplicates.',ARRAYS,lambda a,k:sorted(a,key=lambda x:(abs(x),x))[:k]),
 ('reverse-chunks','Strings','Easy','Reverse text chunks','Reverse each consecutive block of at most {k} characters; concatenate blocks in original order.',STRINGS,lambda a,k:''.join(a[i:i+k][::-1] for i in range(0,len(a),k))),
 ('caesar','Strings','Easy','Alphabet shift','Input contains lowercase ASCII letters. Shift each letter forward by {k} places with z wrapping to a.',STRINGS,lambda a,k:''.join(chr((ord(x)-97+k)%26+97) for x in a)),
 ('repeat-filter','Strings','Easy','Frequent characters','Return sorted distinct characters occurring at least {k} times, joined as a string.',STRINGS,lambda a,k:''.join(sorted(x for x,n in Counter(a).items() if n>=k))),
 ('distinct-substrings','Strings','Medium','Distinct substrings','Return the number of distinct contiguous substrings of length {k}; return zero if shorter.',STRINGS,lambda a,k:len({a[i:i+k] for i in range(len(a)-k+1)})),
 ('vowel-window','Sliding window','Medium','Vowels in windows','Return vowel counts for each contiguous window of {k} characters. Vowels are aeiou; input lowercase.',STRINGS,lambda a,k:[sum(x in 'aeiou' for x in a[i:i+k]) for i in range(len(a)-k+1)]),
 ('remove-runs','Stacks','Medium','Remove repeated groups','Repeatedly delete the leftmost group of exactly {k} adjacent equal characters until no such group remains. Return remaining text.',STRINGS,None),
 ('base-digits','Math','Easy','Digits in a base','Input data is a nonnegative integer. Return its base-{k} digits as integers, most significant first; zero gives [0].',list(range(0,22,3))+[100,255],None),
 ('divisors','Math','Easy','Bounded divisors','Input data is a positive integer. Return its positive divisors at most {k}, ascending.',[1,2,6,12,24,31,60,120],lambda a,k:[x for x in range(1,k+1) if a%x==0]),
 ('mod-powers','Math','Easy','Power remainder','Input data is a nonnegative integer. Return data raised to power {k}, modulo 1000000007.',[0,1,2,3,10,99,1000],lambda a,k:pow(a,k,1000000007)),
 ('stairs','Dynamic programming','Medium','Bounded step staircase','Input data is a stair count n >= 0. Count ordered ways to reach n using steps from 1 through {k}. There is one way to reach zero.',list(range(13)),stairs),
 ('coin-change','Dynamic programming','Medium','Two coin denominations','Input data is a nonnegative amount. Count unordered combinations using unlimited coins of denominations 1 and {k}. Zero has one combination.',list(range(15))+[24,30],change),
 ('matrix-threshold','Matrices','Easy','Threshold by row','Input is a rectangular integer matrix. Return a count per row of entries at least {k}; empty matrix gives [].',GRIDS,lambda a,k:[sum(x>=k for x in row) for row in a]),
 ('matrix-clamp','Matrices','Easy','Bound matrix entries','Input is a rectangular integer matrix. Replace every entry greater than {k} with {k}; preserve all other entries and shape.',GRIDS,lambda a,k:[[min(x,k) for x in row] for row in a]),
 ('islands','Graphs','Hard','Threshold components','Input is a rectangular integer grid. Count connected regions of cells with values at least {k}. Adjacency is horizontal/vertical only; empty gives zero.',GRIDS,flood),
 ('prefix-mod','Prefix sums','Medium','Prefix remainders','Return the remainder modulo {k} of every nonempty prefix sum. Use nonnegative remainders.',ARRAYS,lambda a,k:[sum(a[:i])%k for i in range(1,len(a)+1)]),
]


def remove_runs(text,k):
    while True:
        index = next((i for i in range(len(text)-k+1) if len(set(text[i:i+k]))==1), None)
        if index is None:return text
        text=text[:index]+text[index+k:]


def digits(n,k):
    out=[]
    while n:out.append(n%k);n//=k
    return out[::-1] or [0]


def build():
    problems=[]; tests={}
    for key,topic,difficulty,title,task,fixtures,reference in FAMILIES:
        reference=reference or {'remove-runs':remove_runs,'base-digits':digits}[key]
        for k in range(2,12):
            pid=f'{key}-{k}'; cases=[([a],reference(a,k)) for a in fixtures]
            minutes={'Easy':12,'Medium':22,'Hard':35}[difficulty]
            problems.append(dict(id=pid,title=f'{title} (parameter {k})',family=key,variant=k,topic=topic,difficulty=difficulty,time_limit_seconds=minutes*60,description=task.format(k=k)+' Implement solve(data). Constraints: at most 100 items/characters, integers between -1000 and 1000; matrix dimensions at most 10 x 10; scalar inputs at most 1000, except staircase n <= 30. Return values, do not print.',signature='def solve(data):\n    # Write your solution here\n    pass',examples=[dict(input=repr(cases[1][0][0]),output=repr(cases[1][1]))]))
            tests[pid]=cases
    return problems,tests

PROBLEMS, TESTS = build()
