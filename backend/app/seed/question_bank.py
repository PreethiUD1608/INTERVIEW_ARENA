"""Idempotent seeder for technical domains and predefined question bank."""

from typing import Any, Dict, List

from sqlalchemy.orm import Session

from app.models.domain import Domain
from app.models.question import Question

DOMAINS_DATA: List[Dict[str, Any]] = [
    {
        "name": "Data Structures & Algorithms",
        "slug": "dsa",
        "description": "Arrays, hashing, trees, graphs, sorting, searching, and dynamic programming.",
        "topics": [
            "Arrays & Hashing",
            "Searching & Sorting",
            "Trees & Graphs",
            "Dynamic Programming",
        ],
    },
    {
        "name": "Python & FastAPI Backend",
        "slug": "python-backend",
        "description": "Python fundamentals, async I/O, REST APIs, FastAPI dependencies, and backend security.",
        "topics": [
            "Python Core",
            "REST APIs & FastAPI",
            "Async I/O",
            "Authentication & Security",
        ],
    },
    {
        "name": "Databases & SQL",
        "slug": "databases-sql",
        "description": "Relational modeling, normalization, SQL joins, indexing, and ACID transactions.",
        "topics": [
            "Normalization",
            "Joins & Aggregations",
            "Indexing",
            "ACID Transactions",
        ],
    },
    {
        "name": "Operating Systems",
        "slug": "operating-systems",
        "description": "Processes, threads, CPU scheduling, deadlocks, and virtual memory.",
        "topics": [
            "Processes & Threads",
            "CPU Scheduling",
            "Deadlocks",
            "Virtual Memory",
        ],
    },
    {
        "name": "Computer Networks",
        "slug": "computer-networks",
        "description": "TCP/UDP, HTTP/HTTPS, TLS handshakes, DNS resolution, and load balancing.",
        "topics": [
            "TCP & UDP",
            "HTTP & HTTPS",
            "DNS Resolution",
            "Load Balancing",
        ],
    },
    {
        "name": "OOP & System Design",
        "slug": "system-design",
        "description": "SOLID principles, design patterns, caching, rate limiting, and scalable services.",
        "topics": [
            "SOLID Principles",
            "Caching Strategies",
            "Rate Limiting",
            "Scalable APIs",
        ],
    },
]

QUESTIONS_DATA: List[Dict[str, Any]] = [
    # DSA (Coding Problems)
    {
        "domain_slug": "dsa",
        "topic": "Arrays & Hashing",
        "difficulty": "Beginner",
        "question_text": "Coding Problem — Two Sum:\nGiven an integer array `nums` and an integer `target`, write a function `twoSum(nums, target)` that returns the indices `[i, j]` of two distinct elements such that `nums[i] + nums[j] == target`.\n\nExample: `nums = [2, 7, 11, 15], target = 9` -> `[0, 1]`.\nTarget Complexity: O(n) time, O(n) space.",
        "expected_keywords": ["for", "return", "target", "map", "dict", "complement"],
        "expected_components": [
            "Iterate through array while tracking seen values to indices in a hash map",
            "Compute complement (target - num) and check lookup before inserting",
            "Return index pair in O(n) time",
        ],
        "hints": [
            "Avoid nested O(n^2) loops by storing each visited number and its index in a hash map/dictionary.",
            "At index i, check whether (target - nums[i]) already exists in your map.",
        ],
        "sample_answer": "def two_sum(nums, target):\n    seen = {}\n    for i, num in enumerate(nums):\n        diff = target - num\n        if diff in seen:\n            return [seen[diff], i]\n        seen[num] = i\n    return []",
    },
    {
        "domain_slug": "dsa",
        "topic": "Searching & Sorting",
        "difficulty": "Beginner",
        "question_text": "Coding Problem — Binary Search:\nGiven a sorted array of distinct integers `nums` and an integer `target`, write a function `search(nums, target)` that returns the index of `target` if found, or `-1` otherwise.\n\nExample: `nums = [-1, 0, 3, 5, 9, 12], target = 9` -> `4`.\nTarget Complexity: O(log n) time, O(1) space.",
        "expected_keywords": ["while", "left", "right", "mid", "return", "-1"],
        "expected_components": [
            "Initialize left and right pointers and loop while left <= right",
            "Compute midpoint and compare nums[mid] against target to narrow half",
            "Return mid when found or -1 when search space is exhausted",
        ],
        "hints": [
            "Use two pointers `left = 0` and `right = len(nums) - 1`.",
            "Compute `mid = left + (right - left) // 2` and adjust `left = mid + 1` or `right = mid - 1`.",
        ],
        "sample_answer": "def search(nums, target):\n    left, right = 0, len(nums) - 1\n    while left <= right:\n        mid = left + (right - left) // 2\n        if nums[mid] == target:\n            return mid\n        if nums[mid] < target:\n            left = mid + 1\n        else:\n            right = mid - 1\n    return -1",
    },
    {
        "domain_slug": "dsa",
        "topic": "Arrays & Hashing",
        "difficulty": "Intermediate",
        "question_text": "Coding Problem — Group Anagrams:\nGiven an array of strings `strs`, write a function `groupAnagrams(strs)` that groups all anagrams together and returns a list of groups.\n\nExample: `strs = [\"eat\", \"tea\", \"tan\", \"ate\", \"nat\", \"bat\"]` -> `[[\"eat\",\"tea\",\"ate\"], [\"tan\",\"nat\"], [\"bat\"]]`.\nTarget Complexity: O(n * k log k) or O(n * k).",
        "expected_keywords": ["for", "sort", "map", "dict", "append", "return"],
        "expected_components": [
            "Normalize each string (sorted characters or 26-letter frequency key) as hash key",
            "Group original strings under matching key in a hash map/dictionary",
            "Return grouped lists",
        ],
        "hints": [
            "Two strings are anagrams if and only if their sorted character sequences (or character count tuples) match.",
            "Use that canonical key in a dictionary/map to collect groups.",
        ],
        "sample_answer": "from collections import defaultdict\n\ndef group_anagrams(strs):\n    groups = defaultdict(list)\n    for word in strs:\n        key = tuple(sorted(word))\n        groups[key].append(word)\n    return list(groups.values())",
    },
    {
        "domain_slug": "dsa",
        "topic": "Trees & Graphs",
        "difficulty": "Intermediate",
        "question_text": "Coding Problem — Number of Islands (Grid BFS/DFS):\nGiven an `m x n` 2D grid of `'1'` (land) and `'0'` (water), write a function `numIslands(grid)` that counts and returns the number of islands (4-directionally connected `'1'` cells).\n\nExample: `grid = [[\"1\",\"1\",\"0\"],[\"1\",\"0\",\"0\"],[\"0\",\"0\",\"1\"]]` -> `2`.",
        "expected_keywords": ["for", "dfs", "bfs", "queue", "visited", "return"],
        "expected_components": [
            "Nested loop over grid cells to trigger DFS/BFS when encountering unvisited '1'",
            "Mark visited land cells (e.g. set to '0' or visited set) with boundary checks",
            "Increment island counter once per traversal start",
        ],
        "hints": [
            "When you find a `'1'`, increment the island count and sink/mark the entire connected component using DFS or BFS.",
            "Check row and column bounds before recursing or pushing to a queue.",
        ],
        "sample_answer": "def num_islands(grid):\n    if not grid:\n        return 0\n    rows, cols = len(grid), len(grid[0])\n    def dfs(r, c):\n        if r < 0 or c < 0 or r >= rows or c >= cols or grid[r][c] != '1':\n            return\n        grid[r][c] = '0'\n        dfs(r + 1, c); dfs(r - 1, c); dfs(r, c + 1); dfs(r, c - 1)\n    count = 0\n    for r in range(rows):\n        for c in range(cols):\n            if grid[r][c] == '1':\n                count += 1\n                dfs(r, c)\n    return count",
    },
    {
        "domain_slug": "dsa",
        "topic": "Dynamic Programming",
        "difficulty": "Advanced",
        "question_text": "Coding Problem — Coin Change (Minimum Coins):\nGiven an integer array `coins` representing coin denominations and an integer `amount`, write a function `coinChange(coins, amount)` returning the fewest coins needed to make `amount`, or `-1` if impossible.\n\nExample: `coins = [1, 2, 5], amount = 11` -> `3` (`5 + 5 + 1`).\nTarget Complexity: O(amount * len(coins)).",
        "expected_keywords": ["dp", "for", "min", "amount", "return", "-1"],
        "expected_components": [
            "Initialize 1D DP array of size amount + 1 with sentinel > amount and dp[0] = 0",
            "Transition dp[a] = min(dp[a], 1 + dp[a - coin]) for valid coins",
            "Return dp[amount] if reachable else -1",
        ],
        "hints": [
            "Define `dp[x]` as the minimum coins needed to sum to `x`, starting with `dp[0] = 0`.",
            "For each amount from 1 to `amount`, try subtracting each coin denomination.",
        ],
        "sample_answer": "def coin_change(coins, amount):\n    dp = [amount + 1] * (amount + 1)\n    dp[0] = 0\n    for a in range(1, amount + 1):\n        for c in coins:\n            if c <= a:\n                dp[a] = min(dp[a], 1 + dp[a - c])\n    return dp[amount] if dp[amount] <= amount else -1",
    },
    # Python & FastAPI Backend
    {
        "domain_slug": "python-backend",
        "topic": "Python Core",
        "difficulty": "Beginner",
        "question_text": "Explain the difference between mutable and immutable types in Python with examples, and why dictionary keys must be hashable.",
        "expected_keywords": ["mutable", "immutable", "list", "tuple", "hash", "dictionary"],
        "expected_components": [
            "Mutable (list, dict, set) vs immutable (int, str, tuple) objects",
            "In-place modification vs creating new objects",
            "Dictionary keys require stable hash values during their lifetime",
        ],
        "hints": [
            "What happens to a key's bucket position if its hash changes after insertion?",
            "Give examples of built-in container types in each category.",
        ],
        "sample_answer": "Immutable objects like int, str, and tuple cannot be altered after creation, whereas mutable objects like list and dict can change in place. Dictionary keys must be hashable (typically immutable) so their hash value never changes after insertion, preserving O(1) lookup integrity.",
    },
    {
        "domain_slug": "python-backend",
        "topic": "REST APIs & FastAPI",
        "difficulty": "Intermediate",
        "question_text": "How does FastAPI use Pydantic and dependency injection (`Depends`) to validate requests and manage database sessions cleanly?",
        "expected_keywords": ["Pydantic", "validation", "Depends", "yield", "422", "session"],
        "expected_components": [
            "Pydantic models enforce type validation and return 422 errors automatically",
            "Depends injects reusable resources such as DB sessions or auth checks",
            "Generator dependencies with yield ensure session cleanup after request completion",
        ],
        "hints": [
            "Think about how request schemas are declared and how `get_db` uses `yield` and `finally`.",
        ],
        "sample_answer": "FastAPI inspects Python type hints and Pydantic models to parse, validate, and document incoming JSON payloads, automatically returning HTTP 422 on invalid data. Dependency injection via `Depends()` composes shared logic like JWT verification and `get_db` generator sessions, where `yield` runs cleanup (`db.close()`) after the route returns.",
    },
    {
        "domain_slug": "python-backend",
        "topic": "Async I/O",
        "difficulty": "Advanced",
        "question_text": "When should you define a FastAPI route with `async def` versus regular `def`, and what happens if blocking synchronous I/O runs inside an `async def` handler?",
        "expected_keywords": ["event loop", "blocking", "threadpool", "async", "await", "concurrency"],
        "expected_components": [
            "`async def` runs on the asyncio event loop; sync `def` runs in a worker threadpool",
            "Blocking calls inside `async def` stall the entire event loop",
            "Use non-blocking async drivers with `async def` or regular `def` for sync libraries",
        ],
        "hints": [
            "Consider how FastAPI/Starlette dispatches `def` endpoints versus `async def` endpoints.",
        ],
        "sample_answer": "Use `async def` when awaiting non-blocking async I/O (such as httpx or asyncpg). If you run blocking synchronous code (like time.sleep or sync psycopg2 queries) inside `async def`, it freezes the event loop and blocks other concurrent requests. Regular `def` routes are offloaded by FastAPI to an external threadpool automatically.",
    },
    # Databases & SQL
    {
        "domain_slug": "databases-sql",
        "topic": "Normalization",
        "difficulty": "Beginner",
        "question_text": "Explain 1NF, 2NF, and 3NF in relational database design and why normalization reduces data anomalies.",
        "expected_keywords": ["1NF", "2NF", "3NF", "atomic", "partial dependency", "transitive"],
        "expected_components": [
            "1NF requires atomic column values and no repeating groups",
            "2NF removes partial dependencies on composite primary keys",
            "3NF removes transitive dependencies on non-key attributes, preventing update/insert/delete anomalies",
        ],
        "hints": [
            "Think about atomic values, composite keys, and non-key-to-non-key dependencies.",
        ],
        "sample_answer": "1NF ensures atomic values per cell; 2NF eliminates partial dependencies where non-key columns depend on only part of a composite key; 3NF removes transitive dependencies where non-key columns depend on other non-key columns. Together they eliminate redundancy and insertion, update, and deletion anomalies.",
    },
    {
        "domain_slug": "databases-sql",
        "topic": "Indexing",
        "difficulty": "Intermediate",
        "question_text": "How does a B-Tree index speed up PostgreSQL queries, and what are the trade-offs of adding too many indexes to a write-heavy table?",
        "expected_keywords": ["B-Tree", "lookup", "sequential scan", "insert", "update", "storage"],
        "expected_components": [
            "Balanced tree structure enables O(log n) range and equality lookups without full table scans",
            "Write operations (INSERT, UPDATE, DELETE) must maintain every index",
            "Extra disk storage and memory overhead",
        ],
        "hints": [
            "Compare read acceleration against the cost paid during every INSERT or UPDATE.",
        ],
        "sample_answer": "A B-Tree index keeps sorted key pointers in a balanced tree so PostgreSQL can locate matching rows in O(log n) instead of a full sequential scan. However, every INSERT, UPDATE, or DELETE must also update all relevant indexes, slowing write throughput and consuming additional disk/RAM.",
    },
    {
        "domain_slug": "databases-sql",
        "topic": "ACID Transactions",
        "difficulty": "Advanced",
        "question_text": "Describe the four ACID properties and explain how PostgreSQL isolation levels prevent phenomena like dirty reads and non-repeatable reads.",
        "expected_keywords": ["Atomicity", "Consistency", "Isolation", "Durability", "Read Committed", "Serializable"],
        "expected_components": [
            "Definitions of Atomicity, Consistency, Isolation, and Durability",
            "Read Committed vs Repeatable Read vs Serializable isolation guarantees",
            "MVCC / locking behavior for concurrent transactions",
        ],
        "hints": [
            "Break down the ACID acronym first, then compare PostgreSQL's default Read Committed against Repeatable Read/Serializable.",
        ],
        "sample_answer": "ACID stands for Atomicity (all-or-nothing), Consistency (valid constraints preserved), Isolation (concurrent transactions don't corrupt each other), and Durability (committed writes survive crashes). PostgreSQL uses MVCC: Read Committed prevents dirty reads, Repeatable Read prevents non-repeatable reads, and Serializable prevents phantom/serialization anomalies.",
    },
    # Operating Systems
    {
        "domain_slug": "operating-systems",
        "topic": "Processes & Threads",
        "difficulty": "Beginner",
        "question_text": "What are the key differences between a process and a thread in terms of memory space, context switching overhead, and inter-communication?",
        "expected_keywords": ["address space", "shared memory", "context switch", "heap", "stack", "IPC"],
        "expected_components": [
            "Processes have isolated address spaces; threads share process heap/code",
            "Each thread has its own stack and registers",
            "Thread switching is lighter than process switching and communication is faster via shared memory",
        ],
        "hints": [
            "Contrast what is shared vs private inside a process with multiple threads.",
        ],
        "sample_answer": "A process runs in an isolated virtual address space and communicates via IPC (pipes, sockets), making creation and context switching heavier. Threads within the same process share code, data, and heap while keeping private stacks and registers, allowing faster context switches and shared-memory communication with synchronization.",
    },
    {
        "domain_slug": "operating-systems",
        "topic": "Deadlocks",
        "difficulty": "Intermediate",
        "question_text": "State the four Coffman conditions required for a deadlock and explain one practical strategy to prevent deadlocks in multithreaded code.",
        "expected_keywords": ["mutual exclusion", "hold and wait", "no preemption", "circular wait", "lock ordering"],
        "expected_components": [
            "Mutual exclusion, hold and wait, no preemption, circular wait",
            "Breaking any one condition prevents deadlock (e.g., global lock ordering breaks circular wait)",
        ],
        "hints": [
            "Think about how acquiring multiple mutexes in a consistent order avoids cycles.",
        ],
        "sample_answer": "Deadlock requires mutual exclusion, hold and wait, no preemption, and circular wait. A practical prevention technique is enforcing a strict global lock-acquisition order across all threads, which breaks the circular wait condition.",
    },
    {
        "domain_slug": "operating-systems",
        "topic": "Virtual Memory",
        "difficulty": "Advanced",
        "question_text": "Explain how paging, page tables, and the TLB work together to translate virtual addresses to physical addresses, and what triggers a page fault.",
        "expected_keywords": ["page table", "TLB", "virtual address", "page fault", "frame", "MMU"],
        "expected_components": [
            "Virtual memory split into fixed-size pages mapped to physical frames",
            "MMU consults TLB cache first before walking page tables",
            "Page fault occurs when valid page is not currently resident in RAM",
        ],
        "hints": [
            "Trace the hardware path from CPU virtual address to MMU, TLB hit/miss, and OS trap.",
        ],
        "sample_answer": "Virtual addresses split into a page number and offset. The MMU checks the Translation Lookaside Buffer (TLB) for a fast cached virtual-to-physical frame mapping; on a TLB miss, it walks the page table. If the page table entry marks the page as not present in RAM, a page fault traps to the OS to load it from disk.",
    },
    # Computer Networks
    {
        "domain_slug": "computer-networks",
        "topic": "TCP & UDP",
        "difficulty": "Beginner",
        "question_text": "Compare TCP and UDP in terms of reliability, ordering, connection setup, and real-world use cases.",
        "expected_keywords": ["handshake", "reliable", "ordered", "connectionless", "congestion", "streaming"],
        "expected_components": [
            "TCP is connection-oriented with 3-way handshake, ACKs, ordering, and congestion control",
            "UDP is connectionless, low-overhead, and does not guarantee delivery or order",
            "Use cases: HTTP/DBs (TCP) vs DNS/real-time gaming/video (UDP)",
        ],
        "hints": [
            "Mention the 3-way handshake and retransmission vs minimal header latency.",
        ],
        "sample_answer": "TCP establishes a connection via a 3-way handshake and guarantees ordered, reliable delivery through sequence numbers, ACKs, and retransmission—ideal for HTTP and file transfers. UDP is connectionless with minimal overhead and no delivery guarantees, making it ideal for real-time audio/video, gaming, and DNS queries.",
    },
    {
        "domain_slug": "computer-networks",
        "topic": "HTTP & HTTPS",
        "difficulty": "Intermediate",
        "question_text": "How does HTTPS secure HTTP traffic during a TLS handshake, and why does TLS combine asymmetric and symmetric encryption?",
        "expected_keywords": ["TLS", "certificate", "asymmetric", "symmetric", "session key", "integrity"],
        "expected_components": [
            "Server identity verified via X.509 certificate and CA trust chain",
            "Asymmetric key exchange establishes a shared session key",
            "Symmetric encryption handles bulk data transfer efficiently",
        ],
        "hints": [
            "Think about why public-key cryptography is not used to encrypt every HTTP payload byte.",
        ],
        "sample_answer": "During the TLS handshake, the client verifies the server's certificate and uses asymmetric cryptography (e.g., ECDHE) to securely agree on a shared symmetric session key. Symmetric encryption (like AES-GCM) is then used for actual HTTP traffic because it is orders of magnitude faster while providing confidentiality and integrity.",
    },
    # OOP & System Design
    {
        "domain_slug": "system-design",
        "topic": "SOLID Principles",
        "difficulty": "Intermediate",
        "question_text": "Explain the Single Responsibility Principle (SRP) and Dependency Inversion Principle (DIP) with a practical backend code example.",
        "expected_keywords": ["Single Responsibility", "Dependency Inversion", "abstraction", "coupling", "interface", "testability"],
        "expected_components": [
            "SRP: a module/class should have one cohesive reason to change",
            "DIP: high-level business logic depends on abstractions rather than concrete implementations",
            "Benefits for maintainability and unit testing",
        ],
        "hints": [
            "Think about separating HTTP routing, evaluation business logic, and LLM client adapters.",
        ],
        "sample_answer": "SRP states that a class or module should own one cohesive responsibility—for example, separating FastAPI route parsing from answer evaluation logic. DIP states that high-level services should depend on interfaces/abstractions rather than concrete external SDKs, enabling easy swapping and isolated unit testing.",
    },
    {
        "domain_slug": "system-design",
        "topic": "Rate Limiting",
        "difficulty": "Advanced",
        "question_text": "Compare the Token Bucket and Fixed Window Counter rate-limiting algorithms, and explain how you would enforce rate limits in a distributed API.",
        "expected_keywords": ["token bucket", "fixed window", "burst", "Redis", "atomic", "edge"],
        "expected_components": [
            "Fixed window suffers from boundary burst spikes",
            "Token bucket allows controlled bursts while enforcing average refill rate",
            "Distributed enforcement using shared atomic store like Redis (Lua script)",
        ],
        "hints": [
            "Consider what happens at 11:59:59 and 12:00:01 in a fixed window, and why in-memory counters fail across multiple API servers.",
        ],
        "sample_answer": "Fixed Window Counters reset at fixed intervals and can permit 2x traffic across window boundaries. Token Bucket refills tokens at a steady rate up to a bucket capacity, smoothly handling short bursts. Across multiple backend instances, rate limit state is stored centrally in Redis using atomic Lua scripts to avoid race conditions.",
    },
    # Expanded DSA Coding Problems
    {
        "domain_slug": "dsa",
        "topic": "Searching & Sorting",
        "difficulty": "Intermediate",
        "question_text": "Coding Problem — Merge Two Sorted Arrays In-Place:\nGiven integer arrays `nums1` (with length `m + n`, last `n` slots are `0`) and `nums2` of length `n`, write `merge(nums1, m, nums2, n)` to merge `nums2` into `nums1` in sorted non-decreasing order in-place.\n\nExample: `nums1 = [1,2,3,0,0,0], m = 3, nums2 = [2,5,6], n = 3` -> `nums1 = [1,2,2,3,5,6]`.\nTarget Complexity: O(m + n) time, O(1) space.",
        "expected_keywords": ["while", "m", "n", "nums1", "nums2", "pointer"],
        "expected_components": [
            "Fill nums1 backwards from index m + n - 1 to avoid overwriting elements",
            "Compare largest remaining elements of nums1 and nums2",
            "Copy any leftover elements from nums2",
        ],
        "hints": [
            "Start filling from the back of `nums1` (`k = m + n - 1`) instead of the front.",
            "If `nums2` still has elements after `nums1` pointer reaches 0, copy them into the front.",
        ],
        "sample_answer": "def merge(nums1, m, nums2, n):\n    i, j, k = m - 1, n - 1, m + n - 1\n    while j >= 0:\n        if i >= 0 and nums1[i] > nums2[j]:\n            nums1[k] = nums1[i]\n            i -= 1\n        else:\n            nums1[k] = nums2[j]\n            j -= 1\n        k -= 1",
    },
    {
        "domain_slug": "dsa",
        "topic": "Trees & Graphs",
        "difficulty": "Beginner",
        "question_text": "Coding Problem — Maximum Depth of Binary Tree:\nGiven the `root` of a binary tree (`node.val`, `node.left`, `node.right`), write a function `maxDepth(root)` that returns its maximum depth (number of nodes along the longest root-to-leaf path).\n\nExample: `[3, 9, 20, null, null, 15, 7]` -> `3`.\nTarget Complexity: O(n) time.",
        "expected_keywords": ["root", "if", "return", "left", "right", "max"],
        "expected_components": [
            "Base case returning 0 when root is null/None",
            "Recursive DFS or BFS level-order traversal across left and right subtrees",
            "Return 1 + max(left_depth, right_depth)",
        ],
        "hints": [
            "If `root` is null/None, its depth is `0`.",
            "Recursively compute `maxDepth(root.left)` and `maxDepth(root.right)` and take `1 + max(...)`.",
        ],
        "sample_answer": "def max_depth(root):\n    if root is None:\n        return 0\n    return 1 + max(max_depth(root.left), max_depth(root.right))",
    },
    {
        "domain_slug": "dsa",
        "topic": "Dynamic Programming",
        "difficulty": "Intermediate",
        "question_text": "Coding Problem — Maximum Subarray Sum (Kadane's Algorithm):\nGiven an integer array `nums`, write a function `maxSubArray(nums)` that finds the contiguous subarray with the largest sum and returns its sum.\n\nExample: `nums = [-2, 1, -3, 4, -1, 2, 1, -5, 4]` -> `6` (`[4, -1, 2, 1]`).\nTarget Complexity: O(n) time, O(1) space.",
        "expected_keywords": ["for", "max", "curr", "best", "return", "nums"],
        "expected_components": [
            "Initialize running sum and global max with nums[0]",
            "Update running_sum = max(num, running_sum + num) for each element",
            "Track and return overall maximum sum in O(n) time and O(1) space",
        ],
        "hints": [
            "At each index, decide whether to extend the previous subarray or start fresh at `nums[i]`.",
        ],
        "sample_answer": "def max_sub_array(nums):\n    curr = best = nums[0]\n    for num in nums[1:]:\n        curr = max(num, curr + num)\n        best = max(best, curr)\n    return best",
    },
    {
        "domain_slug": "python-backend",
        "topic": "Authentication & Security",
        "difficulty": "Beginner",
        "question_text": "Why should passwords be hashed with bcrypt instead of stored in plaintext or hashed with plain SHA-256?",
        "expected_keywords": ["salt", "bcrypt", "cost factor", "brute force", "rainbow table", "slow"],
        "expected_components": [
            "Salting prevents identical hashes and rainbow table lookups",
            "bcrypt is intentionally computationally expensive with a configurable work factor",
            "Fast hashes like SHA-256 allow billions of GPU guesses per second",
        ],
        "hints": [
            "Think about speed vs security in password hashing algorithms.",
        ],
        "sample_answer": "Plaintext or fast hashes like SHA-256 let attackers crack passwords rapidly on GPUs or via rainbow tables. bcrypt automatically embeds a unique per-password salt and applies an adjustable work factor that slows brute-force guessing even if the database leaks.",
    },
    {
        "domain_slug": "python-backend",
        "topic": "REST APIs & FastAPI",
        "difficulty": "Beginner",
        "question_text": "What is the difference between HTTP status codes 400, 401, 403, 404, and 422 in REST API design?",
        "expected_keywords": ["400", "401", "403", "404", "422", "authentication", "authorization"],
        "expected_components": [
            "400 Bad Request / 422 Unprocessable Entity for malformed or validation-failing input",
            "401 Unauthorized for missing/invalid authentication",
            "403 Forbidden for authenticated user lacking permission, 404 Not Found for missing resource",
        ],
        "hints": [
            "Distinguish authentication (who you are) from authorization (what you are allowed to access).",
        ],
        "sample_answer": "400 indicates malformed syntax while 422 indicates syntactically valid JSON that fails schema validation. 401 means authentication is missing or invalid, 403 means the authenticated user lacks permission, and 404 means the requested resource does not exist.",
    },
    {
        "domain_slug": "python-backend",
        "topic": "Authentication & Security",
        "difficulty": "Intermediate",
        "question_text": "Explain the structure of a JSON Web Token (JWT) and how a FastAPI server verifies it without querying a session store.",
        "expected_keywords": ["header", "payload", "signature", "secret", "exp", "stateless"],
        "expected_components": [
            "Three Base64URL parts: Header, Payload (claims), Signature",
            "Server verifies HMAC/asymmetric signature using secret/public key",
            "Checks expiration (`exp`) claim for stateless validation",
        ],
        "hints": [
            "Remember JWTs are signed, not encrypted by default—anyone can decode the payload.",
        ],
        "sample_answer": "A JWT has three Base64URL-encoded segments: Header (algorithm/type), Payload (claims like sub and exp), and Signature. The backend recomputes and verifies the signature with its secret key and checks `exp`, authenticating the user statelessly without looking up a server session table.",
    },
    {
        "domain_slug": "databases-sql",
        "topic": "Joins & Aggregations",
        "difficulty": "Beginner",
        "question_text": "Explain the difference between INNER JOIN, LEFT JOIN, and the difference between WHERE and HAVING in SQL.",
        "expected_keywords": ["INNER JOIN", "LEFT JOIN", "NULL", "WHERE", "GROUP BY", "HAVING"],
        "expected_components": [
            "INNER JOIN returns only matching rows; LEFT JOIN preserves all left rows with NULLs for non-matches",
            "WHERE filters rows before grouping; HAVING filters aggregated groups after GROUP BY",
        ],
        "hints": [
            "Trace the SQL execution order: FROM/JOIN -> WHERE -> GROUP BY -> HAVING.",
        ],
        "sample_answer": "INNER JOIN returns rows matching in both tables, while LEFT JOIN keeps every row from the left table and fills unmatched right columns with NULL. WHERE filters individual rows prior to GROUP BY, whereas HAVING filters grouped aggregate results (such as HAVING AVG(score) < 6).",
    },
    {
        "domain_slug": "databases-sql",
        "topic": "Joins & Aggregations",
        "difficulty": "Intermediate",
        "question_text": "What is the N+1 query problem in ORM frameworks like SQLAlchemy, and how do eager loading strategies solve it?",
        "expected_keywords": ["N+1", "lazy loading", "joinedload", "selectinload", "round trips", "ORM"],
        "expected_components": [
            "1 query fetches N parent rows, followed by N separate queries for child relations",
            "Solved with eager loading such as joinedload (SQL JOIN) or selectinload (IN clause)",
            "Reduces database network round-trips significantly",
        ],
        "hints": [
            "Think about what happens when looping over 100 sessions and accessing `session.answers` with lazy loading.",
        ],
        "sample_answer": "The N+1 problem happens when fetching N parent records triggers 1 initial query plus N lazy-loaded child queries inside a loop. In SQLAlchemy, eager loading via `selectinload` or `joinedload` fetches all related rows in 1-2 queries, eliminating excessive database round-trips.",
    },
    {
        "domain_slug": "databases-sql",
        "topic": "Indexing",
        "difficulty": "Advanced",
        "question_text": "Explain composite indexes in PostgreSQL and why column order (the leftmost prefix rule) affects query performance.",
        "expected_keywords": ["composite", "leftmost", "B-Tree", "cardinality", "filter", "EXPLAIN"],
        "expected_components": [
            "Composite index sorts first by leading column, then secondary columns",
            "Queries filtering only on trailing columns generally cannot use the leading B-Tree order efficiently",
            "Order equality columns before range columns and inspect with EXPLAIN ANALYZE",
        ],
        "hints": [
            "Compare searching a phone book sorted by (Last Name, First Name) when you only know First Name.",
        ],
        "sample_answer": "A composite B-Tree index on (A, B) sorts entries primarily by A and secondarily by B. Queries filtering on A or (A, B) use the index efficiently, while filtering only on B skips the leading prefix. Place high-selectivity equality columns before range columns and verify plans with EXPLAIN ANALYZE.",
    },
    {
        "domain_slug": "operating-systems",
        "topic": "CPU Scheduling",
        "difficulty": "Beginner",
        "question_text": "Compare Round Robin and Shortest Job First (SJF) CPU scheduling algorithms, including starvation and turnaround trade-offs.",
        "expected_keywords": ["time quantum", "preemptive", "starvation", "turnaround", "response time", "convoy"],
        "expected_components": [
            "SJF minimizes average waiting time but can starve long jobs",
            "Round Robin gives fair CPU time slices (quantum) with good interactive response time",
            "Quantum too small increases context-switch overhead; too large mimics FCFS",
        ],
        "hints": [
            "Think about interactive responsiveness vs minimum average wait time.",
        ],
        "sample_answer": "SJF schedules the shortest burst first, minimizing average waiting time, but long processes may suffer starvation. Round Robin cycles through ready processes using a fixed time quantum, preventing starvation and ensuring fast response times, though overly small quanta add context-switch overhead.",
    },
    {
        "domain_slug": "operating-systems",
        "topic": "Processes & Threads",
        "difficulty": "Intermediate",
        "question_text": "What is a race condition in concurrent programming, and how do mutexes and semaphores differ in controlling access?",
        "expected_keywords": ["race condition", "critical section", "mutex", "semaphore", "ownership", "atomic"],
        "expected_components": [
            "Race condition occurs when outcome depends on non-deterministic thread interleaving on shared state",
            "Mutex provides mutual exclusion with thread ownership (lock/unlock by same thread)",
            "Semaphore is a signaling counter allowing up to N concurrent accesses without strict ownership",
        ],
        "hints": [
            "Contrast binary locking ownership against counting resource permits or signaling.",
        ],
        "sample_answer": "A race condition happens when concurrent threads access and mutate shared data unsafely, making results timing-dependent. A mutex enforces exclusive access to a critical section and is owned by the locking thread. A semaphore maintains a counter for signaling or limiting N concurrent users without strict lock ownership.",
    },
    {
        "domain_slug": "operating-systems",
        "topic": "Virtual Memory",
        "difficulty": "Intermediate",
        "question_text": "What is thrashing in virtual memory systems, and what causes it?",
        "expected_keywords": ["thrashing", "page fault", "working set", "RAM", "disk", "CPU utilization"],
        "expected_components": [
            "System spends more time swapping pages to/from disk than executing instructions",
            "Caused when combined working sets of active processes exceed physical RAM",
            "CPU utilization collapses while disk I/O spikes",
        ],
        "hints": [
            "Think about what happens when too many memory-hungry processes run simultaneously.",
        ],
        "sample_answer": "Thrashing occurs when physical memory is overcommitted so active processes continually trigger page faults and swap pages between RAM and disk. Because disk I/O is orders of magnitude slower than RAM, CPU utilization drops sharply while the OS spends most of its time paging.",
    },
    {
        "domain_slug": "computer-networks",
        "topic": "DNS Resolution",
        "difficulty": "Beginner",
        "question_text": "Walk through what happens during DNS resolution when a browser requests a domain name for the first time.",
        "expected_keywords": ["cache", "recursive resolver", "root", "TLD", "authoritative", "TTL"],
        "expected_components": [
            "Checks browser/OS cache first",
            "Recursive resolver queries Root -> TLD -> Authoritative nameserver",
            "Returns IP address cached according to TTL",
        ],
        "hints": [
            "Trace the hierarchy from local cache to recursive resolver, root servers, TLD, and authoritative DNS.",
        ],
        "sample_answer": "The browser checks its local and OS DNS caches. On a miss, the ISP/recursive resolver queries a Root server (pointing to .com/.org TLD), then the TLD server (pointing to the domain's authoritative nameserver), which returns the A/AAAA IP record. The result is cached for its TTL duration.",
    },
    {
        "domain_slug": "computer-networks",
        "topic": "HTTP & HTTPS",
        "difficulty": "Beginner",
        "question_text": "Compare HTTP GET and POST requests, and explain what idempotency means in HTTP methods.",
        "expected_keywords": ["idempotent", "GET", "POST", "PUT", "DELETE", "body"],
        "expected_components": [
            "GET retrieves resources via URL/query params without side effects",
            "POST submits payloads to create/trigger state changes and is not idempotent",
            "Idempotent methods (GET, PUT, DELETE) produce the same server state when repeated",
        ],
        "hints": [
            "What happens if a client retries the exact same request twice after a network timeout?",
        ],
        "sample_answer": "GET fetches data safely without changing server state, while POST sends a request body to create resources or trigger actions. An HTTP method is idempotent if executing the same request multiple times leaves the server in the same state as executing it once—GET, PUT, and DELETE are idempotent, whereas POST is not.",
    },
    {
        "domain_slug": "computer-networks",
        "topic": "Load Balancing",
        "difficulty": "Advanced",
        "question_text": "Compare Layer 4 (Transport) and Layer 7 (Application) load balancers, and explain how health checks prevent cascading failures.",
        "expected_keywords": ["Layer 4", "Layer 7", "TCP", "HTTP", "routing", "health check"],
        "expected_components": [
            "L4 routes based on IP/TCP/UDP ports without inspecting HTTP payloads (ultra-fast)",
            "L7 terminates TLS and inspects HTTP headers/paths/cookies for smart routing",
            "Active/passive health checks remove unhealthy backends from rotation",
        ],
        "hints": [
            "Contrast packet-level TCP forwarding with HTTP path-based routing and TLS termination.",
        ],
        "sample_answer": "A Layer 4 load balancer forwards packets based on IP and TCP/UDP ports with minimal latency and no payload inspection. A Layer 7 load balancer understands HTTP, enabling TLS termination, header/path routing, and sticky cookies. Health checks probe backend endpoints and automatically drain failing instances before errors cascade.",
    },
    {
        "domain_slug": "system-design",
        "topic": "Caching Strategies",
        "difficulty": "Beginner",
        "question_text": "Explain the Cache-Aside (Lazy Loading) pattern and how TTL helps mitigate stale cache data.",
        "expected_keywords": ["cache hit", "cache miss", "database", "TTL", "invalidation", "eviction"],
        "expected_components": [
            "Application checks cache first; on miss, reads DB and populates cache",
            "On writes, application updates DB and invalidates/updates cache",
            "TTL expires stale entries automatically over time",
        ],
        "hints": [
            "Trace both a read hit/miss and a write update flow.",
        ],
        "sample_answer": "In Cache-Aside, the app checks the cache before querying the database. On a cache miss, it fetches from PostgreSQL and stores the result in cache with a Time-To-Live (TTL). On writes, the app invalidates the cached key, while TTL acts as a safety net so stale entries eventually expire.",
    },
    {
        "domain_slug": "system-design",
        "topic": "Scalable APIs",
        "difficulty": "Intermediate",
        "question_text": "Compare horizontal scaling and vertical scaling, and why stateless backend services make horizontal scaling much easier.",
        "expected_keywords": ["horizontal", "vertical", "stateless", "load balancer", "JWT", "single point of failure"],
        "expected_components": [
            "Vertical scaling upgrades CPU/RAM on one machine (hardware ceiling, single point of failure)",
            "Horizontal scaling adds multiple server instances behind a load balancer",
            "Stateless services (e.g. JWT auth + external DB) allow any instance to handle any request",
        ],
        "hints": [
            "Think about what breaks if user session state is stored in one server's local Python dictionary.",
        ],
        "sample_answer": "Vertical scaling adds more CPU/RAM to a single server, hitting hardware limits and leaving a single point of failure. Horizontal scaling runs multiple instances behind a load balancer for higher throughput and resilience. Stateless APIs (using JWTs and external PostgreSQL/Redis state) let any instance serve any request seamlessly.",
    },
    {
        "domain_slug": "system-design",
        "topic": "Caching Strategies",
        "difficulty": "Advanced",
        "question_text": "What is a cache stampede (thundering herd), and how can techniques like request coalescing or jittered TTL prevent it?",
        "expected_keywords": ["stampede", "thundering herd", "hotkey", "expiration", "mutex", "jitter"],
        "expected_components": [
            "Many concurrent requests miss an expired hot key simultaneously and overwhelm the DB",
            "Singleflight / locking coalesces concurrent rebuilds into one DB query",
            "Adding random jitter to TTL spreads expiration times evenly",
        ],
        "hints": [
            "Think about 10,000 requests arriving at the exact millisecond a popular cached key expires.",
        ],
        "sample_answer": "A cache stampede occurs when a popular cached key expires and thousands of concurrent requests hit the database simultaneously to recompute it. It is prevented by request coalescing (singleflight/lock so only one request refreshes the cache), probabilistic early refresh, and adding random TTL jitter.",
    },
]


def seed_domains_and_questions(db: Session) -> dict[str, int]:
    """Ensure all default domains and starter questions exist in the database."""
    domains_created = 0
    questions_created = 0
    slug_to_domain: Dict[str, Domain] = {}

    for item in DOMAINS_DATA:
        existing_domain = db.query(Domain).filter(Domain.slug == item["slug"]).first()
        if existing_domain is None:
            existing_domain = Domain(
                name=item["name"],
                slug=item["slug"],
                description=item["description"],
                topics=item["topics"],
            )
            db.add(existing_domain)
            db.flush()
            domains_created += 1
        slug_to_domain[item["slug"]] = existing_domain

    for q in QUESTIONS_DATA:
        domain = slug_to_domain[q["domain_slug"]]
        exists = (
            db.query(Question)
            .filter(
                Question.domain_id == domain.id,
                Question.question_text == q["question_text"],
            )
            .first()
        )
        if exists is None:
            # Upgrade legacy explanation-only DSA bank prompts cleanly in place
            legacy_dsa = None
            if q["domain_slug"] == "dsa":
                dsa_texts = {
                    item["question_text"]
                    for item in QUESTIONS_DATA
                    if item["domain_slug"] == "dsa"
                }
                legacy_dsa = (
                    db.query(Question)
                    .filter(
                        Question.domain_id == domain.id,
                        Question.topic == q["topic"],
                        Question.difficulty == q["difficulty"],
                        Question.source == "bank",
                        ~Question.question_text.in_(dsa_texts),
                    )
                    .first()
                )

            if legacy_dsa is not None:
                legacy_dsa.question_text = q["question_text"]
                legacy_dsa.expected_keywords = q["expected_keywords"]
                legacy_dsa.expected_components = q["expected_components"]
                legacy_dsa.hints = q["hints"]
                legacy_dsa.sample_answer = q["sample_answer"]
            else:
                db.add(
                    Question(
                        domain_id=domain.id,
                        topic=q["topic"],
                        difficulty=q["difficulty"],
                        question_text=q["question_text"],
                        expected_keywords=q["expected_keywords"],
                        expected_components=q["expected_components"],
                        hints=q["hints"],
                        sample_answer=q["sample_answer"],
                        source="bank",
                    )
                )
                questions_created += 1

    db.commit()
    return {
        "domains_created": domains_created,
        "questions_created": questions_created,
    }
