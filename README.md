# Futoshiki Blitz Solver

[![make.fun competition](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/c/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/johnson007385/futoshiki-blitz-solver/rank.svg)](https://make.fun/c/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/johnson007385/futoshiki-blitz-solver/reward.svg)](https://make.fun/c/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

Entry for the [Futoshiki Blitz: Fastest Inequality Grid Solver](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
competition on [make.fun](https://make.fun).

`main.py` reads a batch of Futoshiki puzzles (grid sizes 4 to 8, up to 32
puzzles) from `/input/<id>.in` and writes the solved grids to
`/output/<id>.out`. Each cell keeps a bitmask of its possible values; a work
queue propagates singleton values out of their row and column and carries
inequality bounds through empty cells. When the queue drains, a hidden-single
pass over the rows and columns that changed assigns any value that fits in
only one cell. Search branches on the cell with the fewest remaining values,
ties broken by the most inequality neighbours.

Python 3.13, standard library only, no network.
