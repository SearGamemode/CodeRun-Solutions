import sys

def main():
    # Read Data
    N: int        = int(sys.stdin.readline())
    n_states: int = N+1
    cubes: list   = []
    
    # Precompute cubes
    i: int = 1
    while i**3 <= N:
        cubes.append(i**3)
        i += 1

    # Битовый список достижимых сумм, номер бита = сумма 
    mask = (1 << (N + 1)) - 1
    # Битовый список, 1 - сумма достижима, 0 - сумма не достижима / не проверена
    # к текущему моменту
    reachable = 1

    for transition in range(1, n_states): 
        next_reachable = 0
        # считаем суммы достижимые на данном переходе
        limit = N - transition + 1
        for cube in cubes:
            if cube > limit:
                break
            # ограничиваем int
            next_reachable |= (reachable & (mask >> cube)) << cube
        reachable = next_reachable 
        # как только бит суммы N обратился в 1, то значит сумма N получена
        # за минимальное количество переходов 
        if (reachable >> N) & 1:
            print(transition)
            return


if __name__ == '__main__':
    main()
