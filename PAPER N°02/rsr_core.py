import random
import gmpy2

def random_split(x, c, m):
    """
    Algorithm 5: Random Split
    Divides x into c shares a1,...,ac such that a1+...+ac = x mod m.
    """
    m = gmpy2.mpz(m)
    x = gmpy2.mpz(x) % m
    shares = []
    total = gmpy2.mpz(0)
    
    for _ in range(c - 1):
        # Generate random integer in [0, m-1]
        bit_len = int(m.bit_length())
        r = random.getrandbits(bit_len) % m
        shares.append(r)
        total = (total + r) % m
        
    last_share = (x - total) % m
    shares.append(last_share)
    return shares

def majority_vote(lst):
    """
    Algorithm 6: Majority Vote using Boyer-Moore
    Returns the majority element if it exists (> len(lst)//2 occurrences), else None.
    """
    if not lst:
        return None
        
    candidate = None
    count = 0
    
    for item in lst:
        if count == 0:
            candidate = item
            count = 1
        elif item == candidate:
            count += 1
        else:
            count -= 1
            
    # Verification phase
    if lst.count(candidate) > len(lst) // 2:
        return candidate
    return None

def fisher_yates_shuffle(lst):
    """
    Fisher-Yates Shuffle
    Randomizes the order of a list in-place.
    """
    n = len(lst)
    for i in range(n - 1, 0, -1):
        j = random.randint(0, i)
        lst[i], lst[j] = lst[j], lst[i]
    return lst

def self_correcting_majority_vote(lst, n):
    """
    Algorithm 7: Self-correcting majority vote
    Calls majority_vote n times, shuffling the input list at each iteration.
    """
    results = []
    completed_loops = 0
    for _ in range(n):
        shuffled = list(lst)
        fisher_yates_shuffle(shuffled)
        res = majority_vote(shuffled)
        results.append(res)
        completed_loops += 1
        
    # Check for loop completion (countermeasure against instruction skip)
    if completed_loops != n:
        return None
        
    return majority_vote(results)
