import sys


def rules(graph, v):
    return [u for u in range(len(graph)) if graph[v][u] == 1]


def BFS_optimizer(graph, root, target):
    queue = [(root, 0)]
    founded_vertices = {root}

    for (vertice, level) in queue:
        if vertice == target:
            return level

        accessable_vertices = rules(graph, vertice)

        queue.extend([
            (u, level + 1)
            for u in accessable_vertices
            if u not in founded_vertices
        ])

        founded_vertices |= set(accessable_vertices)

    return -1


def main():
    read = sys.stdin.buffer.readline

    N = int(read())
    graph = [list(map(int, read().split())) for _ in range(N)]

    S, T = map(int, read().split())

    print(BFS_optimizer(graph, S - 1, T - 1))


if __name__ == '__main__':
    main()