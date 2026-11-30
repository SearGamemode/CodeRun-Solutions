import sys

def main():
    N, M = tuple(map(int, input().split()))
    grid_matrix = []
    cost_matrix = [[0]*M for i in range(N)]
    parent = [[0]*M for i in range(N)]    
    parent[0][0] = None
    
    for i in range(0, N):
        grid_matrix.append(list(map(int, input().split())))

    cost_matrix[0][0] = grid_matrix[0][0]
    for i in range(1, N):
        cost_matrix[i][0] = grid_matrix[i][0] + cost_matrix[i-1][0]
        parent[i][0] = (i-1, 0)

    for j in range(1, M):
        cost_matrix[0][j] = grid_matrix[0][j] + cost_matrix[0][j-1]
        parent[0][j] = (0, j-1)
    
    for i in range(1, N):
        for j in range(1, M):
            if cost_matrix[i-1][j] >= cost_matrix[i][j-1]:
                cost_matrix[i][j] = grid_matrix[i][j] + cost_matrix[i][j-1]
                parent[i][j] = (i, j-1)
            else:
                cost_matrix[i][j] = grid_matrix[i][j] + cost_matrix[i-1][j]
                parent[i][j] = (i-1, j)
    print(cost_matrix[N-1][M-1])


if __name__ == '__main__':
    main()