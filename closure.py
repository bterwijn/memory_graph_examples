import memory_graph as mg
import types
# show functions as separate nodes
mg.config.embedded_types -= {types.FunctionType}
# show function name and variables captured by closure
mg.config.type_to_node[types.FunctionType] = lambda func: mg.Node_Key_Value(
    func,
    [("name", func.__name__)] +
    [(name, cell.cell_contents)
     for name, cell in zip(func.__code__.co_freevars,
                           func.__closure__ or ())]
)

# Output of this Python program?
def add(x=None):
    values = []

    def add_value(y=None):
        y = x if y is None else y
        values.append(y)
        return values

    return add_value

a = add(10)
b = add(30)
c = add

a()
print(a(20), b(), c(40)(), c()(50))
# --- possible answers ---
# A) [20] [30] [40] [50]
# B) [10, 20] [30] [40] [50]
# C) [10, 20] [30] [40, 50]
# D) [10, 20, 30, 40, 50]
# E) RunTimeError
