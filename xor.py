import neural_net as nn
import numpy as np
np.random.seed(1) # use same random numbers each run
mg.extend_numpy()

X = np.array([[0, 0],
              [0, 1],
              [1, 0],
              [1, 1]]).T

T = np.array([[1, 0],  # one-hot encoding 0:[1, 0], 1:[0, 1]
              [0, 1],
              [0, 1],
              [1, 0]]).T

nr_inputs = X.shape[0]
nr_outputs = T.shape[0]
learning_rate = 0.5

layers = [2, nr_outputs]
neural_net = nn.NeuralNet(nr_inputs, layers,
                activation_function=nn.SigmoidActivation(),
                output_activation_function=nn.SoftmaxActivation(),
                loss_function=nn.CategoricalCrossEntropyLoss())

steps = 2000
for i in range(steps):
    neural_net.forward(X)
    neural_net.compute_loss(T)
    print(f'loss: {sum(neural_net.L)}')
    neural_net.backward(T, learning_rate)
    neural_net.clear()  # only for visualization purposes

print("after learning:")
output = neural_net.forward(T)
print(output)
