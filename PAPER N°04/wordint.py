import sys

class Stats:
    def __init__(self):
        self.word_mul = 0
        self.word_add_sub = 0
        self.mem_read = 0
        self.mem_write = 0
        self.trace = []  # To track sequence of 'S' (squaring) and 'M' (multiplication)

    def reset(self):
        self.word_mul = 0
        self.word_add_sub = 0
        self.mem_read = 0
        self.mem_write = 0
        self.trace = []

    def record_mul(self, count=1):
        self.word_mul += count

    def record_add_sub(self, count=1):
        self.word_add_sub += count

    def record_read(self, count=1):
        self.mem_read += count

    def record_write(self, count=1):
        self.mem_write += count

    def record_trace(self, op_type):
        self.trace.append(op_type)

# Global stats instance
stats = Stats()

def get_word(arr, idx):
    """Read a word from array/list `arr` at `idx`. Increment read count."""
    stats.record_read(1)
    if idx < len(arr):
        return arr[idx]
    return 0

def set_word(arr, idx, val):
    """Write a word `val` to array/list `arr` at `idx`. Increment write count."""
    stats.record_write(1)
    while len(arr) <= idx:
        arr.append(0)
    arr[idx] = val

def int_to_words(val, W, length=None):
    """Convert a native Python integer to a list of W-bit words."""
    words = []
    mask = (1 << W) - 1
    temp = val
    if temp == 0:
        words = [0]
    else:
        while temp > 0:
            words.append(temp & mask)
            temp >>= W
    if length is not None:
        while len(words) < length:
            words.append(0)
        words = words[:length]
    return words

def words_to_int(words, W):
    """Convert a list of W-bit words to a native Python integer."""
    val = 0
    for i, w in enumerate(words):
        val += w << (i * W)
    return val

def add_words(A, B, W):
    """
    Adds multi-precision numbers A and B represented as word lists.
    W is the word size (16 or 32).
    Returns a new list of words.
    """
    n = max(len(A), len(B))
    C = []
    carry = 0
    mask = (1 << W) - 1
    for i in range(n):
        ai = get_word(A, i)
        bi = get_word(B, i)
        temp = ai + bi + carry
        carry = temp >> W
        set_word(C, i, temp & mask)
        stats.record_add_sub(1)
    set_word(C, n, carry)
    return C

def sub_words(A, B, W):
    """
    Subtracts multi-precision number B from A. Returns (C, borrow).
    Assumes result is non-negative if borrow is ignored, but propagates borrow.
    """
    n = max(len(A), len(B))
    C = []
    borrow = 0
    mask = (1 << W) - 1
    for i in range(n):
        ai = get_word(A, i)
        bi = get_word(B, i)
        temp = ai - bi - borrow
        if temp < 0:
            temp += (1 << W)
            borrow = 1
        else:
            borrow = 0
        set_word(C, i, temp & mask)
        stats.record_add_sub(1)
    return C, borrow

def clean_leading_zeros(words):
    """Helper to remove leading zeros from a word list, keeping at least length 1."""
    res = list(words)
    while len(res) > 1 and res[-1] == 0:
        res.pop()
    return res
