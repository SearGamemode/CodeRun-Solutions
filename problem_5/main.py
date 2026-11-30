from types import FunctionType


def main():
    DP = {}
    TICKET_COND: FunctionType = lambda cost: cost > 100
    COSTS = []

    N = int(input())

    for _ in range(N):
        cost = int(input())
        COSTS.append(cost)

    def DP_func(num_day: int, n_tickets: int):
        # S_{j} = Optimum(
        #             Func(n_tickets=k+1, S_{j}+cost), if buy and cost > 100, 
        #             Func(n_tickets=k, S_{j}+cost), if buy and cost <= 100,
        #             Func(n_tickets=k-1, S_{j}), if k > 0 and use_ticket
        #         )
        cached = DP.get((num_day, n_tickets))
        if cached is not None:
            return cached

        if num_day == len(COSTS):
            DP[num_day, n_tickets] = 0
            return 0
        
        # Start 1
        if TICKET_COND(COSTS[num_day]):
            first_alt = DP_func(num_day=num_day+1, n_tickets=n_tickets+1) + COSTS[num_day]
        else:
            first_alt = DP_func(num_day=num_day+1, n_tickets=n_tickets) + COSTS[num_day]

        # Start 2
        if n_tickets > 0:
            second_alt = DP_func(num_day=num_day+1, n_tickets=n_tickets-1)
        else:
            second_alt = float('inf')

        if first_alt > second_alt:
            optimum = second_alt
        else:
            optimum = first_alt
            
        DP[num_day, n_tickets] = optimum
        return optimum

    min_cost = DP_func(0, 0)

    used_days = []
    n_tickets = 0

    for day in range(N):
        buy_tickets = (
            n_tickets + 1
            if TICKET_COND(COSTS[day])
            else n_tickets
        )

        buy_cost = (
            COSTS[day] + DP[day + 1, buy_tickets]
        )

        if buy_cost == DP[day, n_tickets]:
            n_tickets = buy_tickets
        else:
            used_days.append(day + 1)
            n_tickets -= 1

    remaining_tickets = n_tickets

    print(min_cost)
    print(remaining_tickets, len(used_days))

    for day in used_days:
        print(day)

if __name__ == '__main__':
    main()
