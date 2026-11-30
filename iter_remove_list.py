
# Output of this Python program?
a = [1, 2, 3, 4]
b = []

for index, x in enumerate(a):
    b.append(x)
    a.remove(x)

print(a, b)
# --- possible answers ---
# A) [] [1, 2, 3, 4]
# B) [2, 4] [1, 3]
# C) [1, 3] [2, 4]
# D) RuntimeError
