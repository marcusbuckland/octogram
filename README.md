## Octogram solver

Solves the Octogram puzzle

### Setup

Requires Python 3 and [NumPy](https://numpy.org/).

The easiest way is with [uv](https://docs.astral.sh/uv/getting-started/installation/), which fetches NumPy for you, so there's nothing else to install:

```
uv run --with numpy Octogram.py
```

Or install NumPy yourself with pip:

```
pip install numpy
```

### Usage

With uv, replace `python` with `uv run --with numpy` in these commands.

```
python Octogram.py              # 8x8 board
python Octogram.py cross
python Octogram.py rectangle    # 4x15 board
python Octogram.py zig_zag
```

The pieces are shuffled on each run, so you'll usually get a different solution, and solve times vary.

### In the browser

Try it at https://marcusbuckland.github.io/octogram/

The page runs `Octogram.py` in your browser using [Pyodide](https://pyodide.org/), so there is nothing to install. To run the page from your own copy:

```
python -m http.server --bind 127.0.0.1
```

Then open http://localhost:8000.
