# Output of this Python program?
def add(x = None):
    values = []

    def add_value(y = None):
        y = x if y is None else y
        values.append(y)
        return values

    return add_value

a = add(10)
b = add(20)
c = add

a()
print(a(30), b(), c(40)(), c()(50))
# --- possible answers ---
# A) [30] [20] [40] [50]
# B) [10, 30] [20] [40] [50]
# C) [10, 30] [20] [40, 50]
# D) [10, 30, 20, 40, 50]
# E) RunTimeError
