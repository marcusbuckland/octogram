// Runs Octogram.py in the browser with Pyodide (Python compiled to WebAssembly).
// It's a worker so that the page stays responsive, and can stop a solve by ending the worker.
import { loadPyodide } from 'https://cdn.jsdelivr.net/pyodide/v314.0.8/full/pyodide.mjs';

const SOLVE = `
import contextlib, io, json, random
from Octogram import Octogram

def solve_puzzle(name):
    octogram = Octogram()
    octogram.generate_pieces()
    random.shuffle(octogram.pieces)
    with contextlib.redirect_stdout(io.StringIO()):
        getattr(octogram, 'solve_' + name)()
    board = octogram.board.tolist()
    return json.dumps(None if any(0 in row for row in board) else board)

solve_puzzle
`;

async function load() {
  const [pyodide, source] = await Promise.all([
    loadPyodide({ packages: ['numpy'] }),
    fetch('Octogram.py').then(response => {
      if (!response.ok) throw new Error(`Octogram.py: ${response.status}`);
      return response.text();
    }),
  ]);
  pyodide.FS.writeFile('Octogram.py', source);
  return pyodide.runPython(SOLVE);
}

const loading = load();
loading.then(
  () => postMessage({ type: 'ready' }),
  error => { console.error(error); postMessage({ type: 'load-failed' }); });

onmessage = async ({ data: name }) => {
  let solvePuzzle;
  try {
    solvePuzzle = await loading;
  } catch {
    return;  // already reported above
  }
  try {
    postMessage({ type: 'done', board: JSON.parse(solvePuzzle(name)) });
  } catch (error) {
    console.error(error);
    postMessage({ type: 'solve-failed' });
  }
};
