import sys
def fnv(s):
    h = 2166136261
    for b in s.lower().encode():
        h = (h * 16777619) & 0xFFFFFFFF
        h ^= b
    return h
for a in sys.argv[1:]: print(a, fnv(a))
