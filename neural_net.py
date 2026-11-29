import numpy as np

def add_bias(input):
    row = np.ones((1, input.shape[1]))
    return np.concatenate((row, input), axis=0)

class SigmoidActivation:
    name = "SigmoidActivation"

    @staticmethod
    def f(x):
        return 1 / (1 + np.exp(-x))

    @staticmethod
    def df(x):
        return SigmoidActivation.f(x) * (1 - SigmoidActivation.f(x))

class SoftmaxActivation:
    name = "SoftmaxActivation"

    # SoftmaxActivation has no df(): its derivative is a full Jacobian matrix, not an
    # elementwise one, so it can only be used as output_activation_function
    # together with CategoricalCrossEntropyLoss. That combination fuses the
    # two derivatives into the simple elementwise form (a - t), see
    # CategoricalCrossEntropyLoss.fused_delta() below.
    @staticmethod
    def f(x):
        # Subtract the per-sample max before exponentiating: softmax is
        # shift-invariant (softmax(x) == softmax(x - max)), so this doesn't
        # change the result, but it keeps exp()'s argument <= 0 and avoids
        # overflow for large logits.
        shifted_x = x - x.max(axis=0, keepdims=True)
        e_x = np.exp(shifted_x)
        return e_x / e_x.sum(axis=0)

class IdentityActivation:
    name = "IdentityActivation"

    @staticmethod
    def f(x):
        return x

    @staticmethod
    def df(x):
        return np.ones_like(x)

class SquaredErrorLoss:
    name = "SquaredErrorLoss"

    @staticmethod
    def f(a, r):
        return np.sum((1/2) * (a - r) ** 2, axis=0)
    
    @staticmethod
    def df(a, r):
        return (a - r)

    @staticmethod
    def fused_delta(output_activation_function, a, z, t):
        # No known simplification for this loss/activation pairing.
        return None

class CategoricalCrossEntropyLoss:
    name = "CategoricalCrossEntropyLoss"
    # Smallest probability allowed in log()/division, to avoid log(0) or
    # divide-by-zero when a predicted probability underflows to exactly 0.
    eps = 1e-12

    @staticmethod
    def f(a, r):
        a = np.clip(a, CategoricalCrossEntropyLoss.eps, 1.0)
        return -np.sum(r * np.log(a), axis=0)
    
    @staticmethod
    def df(a, r):
        a = np.clip(a, CategoricalCrossEntropyLoss.eps, 1.0)
        return -r / a

    @staticmethod
    def fused_delta(output_activation_function, a, z, t):
        # Softmax + categorical cross-entropy simplifies to (a - t),
        # avoiding both the Softmax Jacobian and a division by a in df().
        if isinstance(output_activation_function, SoftmaxActivation):
            return a - t
        return None

# Registries mapping a class's name to the class itself, used by
# NeuralNet.save()/load() to serialize/reconstruct the activation and loss
# functions by name (since they carry no data, the name is all that's needed).
_ACTIVATION_FUNCTIONS = {
    SigmoidActivation.name : SigmoidActivation,
    SoftmaxActivation.name : SoftmaxActivation,
    IdentityActivation.name: IdentityActivation,
}

_LOSS_FUNCTIONS = {
    SquaredErrorLoss.name           : SquaredErrorLoss,
    CategoricalCrossEntropyLoss.name: CategoricalCrossEntropyLoss,
}

class Layer:
    def __init__(self, nr_inputs, nr_outputs):
        print(f'create layer {nr_inputs} x {nr_outputs}')
        self.nr_inputs = nr_inputs
        self.nr_outputs = nr_outputs
        # Scale by 1/sqrt(nr_inputs) (standard Xavier/Glorot-style init):
        # without this, pre-activations z = W @ a grow with nr_inputs (here
        # z's std was ~10 at init for nr_inputs=784), which saturates
        # Sigmoid and overflows Softmax's exp().
        limit = 1 / np.sqrt(nr_inputs)
        self.W = np.random.uniform(-limit, limit, (nr_outputs, nr_inputs + 1))
        self.z = None
        self.a = None
        self.delta = None

    def forward(self, a, last_layer, activation_function):
        self.z = (self.W @ a)
        self.a = activation_function.f(self.z)
        if not last_layer:
            self.a = add_bias(self.a)
        return self.a

    def get_activation(self):
        return self.a

    def update_weights(self, learning_rate, delta, a):
        # Average over the batch (not sum), so learning_rate stays
        # meaningful regardless of batch_size: without this, a larger batch
        # produces a proportionally larger update and can blow up training.
        batch_size = a.shape[1]
        for i in range(batch_size):
            col_a = a[:, i:i+1]
            col_d = delta[:, i:i+1]
            self.W -= (learning_rate / batch_size) * col_d @ col_a.T

    def clear(self):
        self.z = None
        self.a = None
        self.delta = None

def one_hot_accuracy(output, T_test):
    predictions = np.argmax(output, axis=0)
    targets = np.argmax(T_test, axis=0)
    return np.mean(predictions == targets)

class NeuralNet:
    def __init__(self, nr_inputs, layers,
                 activation_function=SigmoidActivation(),
                 output_activation_function=SigmoidActivation(),
                 loss_function=SquaredErrorLoss()):
        self.layers = []
        self.output_activation_function = output_activation_function
        self.activation_function = activation_function
        self.loss_function = loss_function
        self.L = None
        ins = nr_inputs
        for i in range(len(layers)):
            layer = Layer(ins, layers[i])
            self.layers.append(layer)
            ins = layers[i]

    def forward(self, x):
        self.a = add_bias(x)
        a = self.a
        for layer in self.layers:
            last_layer = (layer == self.layers[-1])
            activation_function = ( self.output_activation_function 
                                    if last_layer else 
                                    self.activation_function )
            a = layer.forward(a, last_layer, activation_function)
        return a

    def compute_loss(self, t):
        a = self.layers[-1].a
        loss = self.loss_function.f(a, t)
        self.L = loss
        return loss

    def backward(self, t, learning_rate):
        layer = self.layers[-1]
        # try to fuse delta in output layer for certain loss/activation combinations
        delta = self.loss_function.fused_delta(
            self.output_activation_function, layer.a, layer.z, t)
        if delta is None:  # if fusion not possible, compute delta normally
            if isinstance(self.output_activation_function, SoftmaxActivation):
                raise ValueError(
                    "SoftmaxActivation can only be used as output_activation_function "
                    "together with CategoricalCrossEntropyLoss.")
            dL_da = self.loss_function.df(layer.a, t)
            da_dz = self.output_activation_function.df(layer.z)
            delta = dL_da * da_dz
        for layer_index in reversed(range(len(self.layers))):
            layer = self.layers[layer_index]
            a = (self.a if layer_index == 0 else
                self.layers[layer_index-1].get_activation())
            layer.update_weights(learning_rate, delta, a)
            if layer_index == 0:
                break
            next_layer = self.layers[layer_index-1]
            dz_da = self.activation_function.df(next_layer.z)
            da_dz = layer.W[:, 1:].T
            delta = dz_da * (da_dz @ delta)

    def clear(self):
        self.a = None
        self.L = None
        for layer in self.layers:
            layer.clear()

    def save(self, filename):
        # Save the activation/loss functions (by class name) and all layer
        # weights; nr_inputs/nr_outputs aren't saved since they can be
        # inferred from each W's shape when loading.
        with open(filename, 'wb') as f:
            np.save(f, np.array(type(self.activation_function).__name__))
            np.save(f, np.array(type(self.output_activation_function).__name__))
            np.save(f, np.array(type(self.loss_function).__name__))
            np.save(f, np.array(len(self.layers)))
            for layer in self.layers:
                np.save(f, layer.W)

    def load(self, filename):
        # Load the activation/loss functions and rebuild the layers from
        # scratch, using each saved W's shape to infer nr_inputs/nr_outputs.
        with open(filename, 'rb') as f:
            activation_name = np.load(f).item()
            output_activation_name = np.load(f).item()
            loss_name = np.load(f).item()
            nr_layers = np.load(f).item()
            self.activation_function = _ACTIVATION_FUNCTIONS[activation_name]()
            self.output_activation_function = _ACTIVATION_FUNCTIONS[output_activation_name]()
            self.loss_function = _LOSS_FUNCTIONS[loss_name]()
            self.layers = []
            for _ in range(nr_layers):
                W = np.load(f)
                nr_outputs, nr_inputs_plus_bias = W.shape
                layer = Layer(nr_inputs_plus_bias - 1, nr_outputs)
                layer.W = W
                self.layers.append(layer)
        self.a = None
        self.L = None

    def one_hot_accuracy(self, X_test, T_test):
        output = self.forward(X_test)
        return one_hot_accuracy(output, T_test)
