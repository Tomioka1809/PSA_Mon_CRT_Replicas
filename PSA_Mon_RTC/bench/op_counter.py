# bench/op_counter.py

_squares = 0
_multiplications = 0
_reductions = 0
_garner_ops = 0
_weighted_squares = 0.0
_weighted_multiplications = 0.0
_weighted_reductions = 0.0
_weighted_garner_ops = 0.0

def reset():
    global _squares, _multiplications, _reductions, _garner_ops
    global _weighted_squares, _weighted_multiplications, _weighted_reductions, _weighted_garner_ops
    _squares = 0
    _multiplications = 0
    _reductions = 0
    _garner_ops = 0
    _weighted_squares = 0.0
    _weighted_multiplications = 0.0
    _weighted_reductions = 0.0
    _weighted_garner_ops = 0.0

def count_square(bits=2048):
    global _squares, _weighted_squares
    _squares += 1
    _weighted_squares += (bits / 2048.0) ** 2

def count_multiply(bits=2048):
    global _multiplications, _weighted_multiplications
    _multiplications += 1
    _weighted_multiplications += (bits / 2048.0) ** 2

def count_reduction(bits=2048):
    global _reductions, _weighted_reductions
    _reductions += 1
    _weighted_reductions += (bits / 2048.0) ** 2

def count_garner(bits=2048):
    global _garner_ops, _weighted_garner_ops
    _garner_ops += 1
    _weighted_garner_ops += (bits / 2048.0) ** 2

def get_counts():
    return _squares, _multiplications, _reductions, _garner_ops

def get_weighted_counts():
    return _weighted_squares, _weighted_multiplications, _weighted_reductions, _weighted_garner_ops

