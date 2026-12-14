import memory_graph as mg
import numpy as np
import matplotlib.pyplot as plt
import os

mg.extend_numpy()
PLOT_FILENAME = "plot.png"

def main():
    X = generate_data()
    K = 3
    centroids = initialize_centroids(X, K)
    labels = assign_clusters(X, centroids)
    visualize(X, labels, centroids)

    max_iterations = 20
    for _ in range(max_iterations):
        prev_centroids = centroids
        centroids, labels = update_kmeans(X, centroids, labels)
        if np.allclose(centroids, prev_centroids):
            break
        visualize(X, labels, centroids)

def generate_data():
    return np.concatenate([
        np.random.randn(100, 2) + [0, 0],
        np.random.randn(100, 2) + [5, 0],
        np.random.randn(100, 2) + [2, 5]
    ])


def initialize_centroids(X, k):
    indices = np.random.choice(len(X), k, replace=False)
    return X[indices].copy()

def assign_clusters(X, centroids):
    distances = np.linalg.norm(X[:, None] - centroids, axis=2)
    return np.argmin(distances, axis=1)

def update_kmeans(X, centroids, labels):
    centroids = update_centroids(X, labels, centroids)
    labels = assign_clusters(X, centroids)
    return centroids, labels

def update_centroids(X, labels, centroids):
    new_centroids = centroids.copy()

    for i in range(len(centroids)):
        cluster = X[labels == i]

        if len(cluster) > 0:
            new_centroids[i] = cluster.mean(axis=0)

    return new_centroids

def visualize(X, labels, centroids):
    plt.figure()
    plt.scatter(X[:, 0], X[:, 1], c=labels, cmap="viridis")
    plt.scatter(centroids[:, 0], centroids[:, 1],
                c="red", marker="X", s=200)
    plt.axis("equal")
    plt.savefig(PLOT_FILENAME)
    plt.close()


if __name__ == "__main__":
    plt.clf()  # clear figure
    if os.path.exists(PLOT_FILENAME):
        os.remove(PLOT_FILENAME)  # remove old figure
    image = {mg.html_str(f'<IMG SRC="{PLOT_FILENAME}"/>')}
    main()
