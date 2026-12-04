import tkinter as tk
from tkinter import messagebox, simpledialog, ttk
import random
import time

class KenKenSolver:
    # (نفس تعريف الكلاس كما في الكود السابق)

    def __init__(self, grid_size, cages):
        self.grid_size = grid_size
        self.cages = cages
        self.grid = [[0]*grid_size for _ in range(grid_size)]

    def is_valid(self, row, col, num):
        for i in range(self.grid_size):
            if self.grid[row][i] == num or self.grid[i][col] == num:
                return False
        for cage in self.cages:
            if (row, col) in cage['cells']:
                vals = [self.grid[r][c] for r,c in cage['cells']]
                vals = [num if (r==row and c==col) else v for (r,c), v in zip(cage['cells'], vals)]
                if 0 in vals:
                    if not self.cage_can_be_satisfied_partial(vals, cage['target'], cage['operation']):
                        return False
                else:
                    if not self.validate_cage(vals, cage['target'], cage['operation']):
                        return False
        return True

    def cage_can_be_satisfied_partial(self, vals, target, op):
        if op == '+':
            s = sum(v for v in vals if v != 0)
            return s <= target
        elif op == '*':
            p = 1
            for v in vals:
                if v != 0:
                    p *= v
            return p <= target
        elif op in '-/':
            return True
        return True

    def validate_cage(self, values, target, op):
        if op == '+':
            return sum(values) == target
        elif op == '-':
            if len(values) != 2:
                return False
            return abs(values[0] - values[1]) == target
        elif op == '*':
            p = 1
            for v in values:
                p *= v
            return p == target
        elif op == '/':
            if len(values) != 2:
                return False
            a,b=values
            if b == 0 or a == 0:
                return False
            return (a / b == target and a % b == 0) or (b / a == target and b % a == 0)
        return False

    def find_empty(self):
        for r in range(self.grid_size):
            for c in range(self.grid_size):
                if self.grid[r][c] == 0:
                    return (r, c)
        return None

    def solve_backtracking(self):
        empty = self.find_empty()
        if not empty:
            return True
        r, c = empty
        for num in range(1, self.grid_size + 1):
            if self.is_valid(r, c, num):
                self.grid[r][c] = num
                if self.solve_backtracking():
                    return True
                self.grid[r][c] = 0
        return False

class GeneticKenKen:
    # (نفس تعريف الكلاس كما في الكود السابق)
    def __init__(self, grid_size, cages, pop_size=200, mutation_rate=0.1, max_gen=5000):
        self.grid_size = grid_size
        self.cages = cages
        self.pop_size = pop_size
        self.mutation_rate = mutation_rate
        self.max_gen = max_gen
        self.population = [self.random_individual() for _ in range(pop_size)]

    def random_individual(self):
        base = list(range(1, self.grid_size + 1))
        ind = []
        for _ in range(self.grid_size):
            row = base[:]
            random.shuffle(row)
            ind.append(row)
        return ind

    def fitness(self, ind):
        errors = 0
        for c in range(self.grid_size):
            col = [ind[r][c] for r in range(self.grid_size)]
            errors += self.grid_size - len(set(col))
        for cage in self.cages:
            vals = [ind[r][c] for r, c in cage['cells']]
            if not self.validate_cage(vals, cage['target'], cage['operation']):
                errors += 1
        return errors

    def validate_cage(self, values, target, op):
        if op == '+':
            return sum(values) == target
        elif op == '-':
            if len(values) != 2:
                return False
            return abs(values[0] - values[1]) == target
        elif op == '*':
            p = 1
            for v in values:
                p *= v
            return p == target
        elif op == '/':
            if len(values) != 2:
                return False
            a, b = values
            if b == 0 or a == 0:
                return False
            return (a / b == target and a % b == 0) or (b / a == target and b % a == 0)
        return False

    def tournament_select(self, pop, k=5):
        selected = random.sample(pop, k)
        selected.sort(key=self.fitness)
        return selected[0]

    def crossover(self, p1, p2):
        cp = random.randint(1, self.grid_size - 1)
        return p1[:cp] + p2[cp:]

    def mutate(self, ind):
        for row in ind:
            if random.random() < self.mutation_rate:
                i, j = random.sample(range(self.grid_size), 2)
                row[i], row[j] = row[j], row[i]

    def solve(self):
        pop = self.population
        best_sol = None
        best_fit = float('inf')
        for gen in range(self.max_gen):
            pop.sort(key=self.fitness)
            if self.fitness(pop[0]) == 0:
                return pop[0], gen, True
            if self.fitness(pop[0]) < best_fit:
                best_fit = self.fitness(pop[0])
                best_sol = pop[0]
            new_pop = pop[:self.pop_size // 10]
            while len(new_pop) < self.pop_size:
                p1 = self.tournament_select(pop)
                p2 = self.tournament_select(pop)
                child = self.crossover(p1, p2)
                self.mutate(child)
                new_pop.append(child)
            pop = new_pop
        return best_sol, self.max_gen, False

class KenKenGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("KenKen Puzzle Solver")
        self.geometry("600x700")
        self.resizable(False, False)

        self.grid_size = None
        self.cages = []

        self.create_widgets()

    def create_widgets(self):
        frame = tk.Frame(self)
        frame.pack(pady=10)

        tk.Label(frame, text="Enter grid size N (3-9):").grid(row=0, column=0)
        self.grid_size_entry = tk.Entry(frame, width=5)
        self.grid_size_entry.grid(row=0, column=1)

        self.cages_text = tk.Text(self, height=15, width=70)
        self.cages_text.pack(pady=10)
        self.cages_text.insert(tk.END, "# Enter cages, one per line:\n")
        self.cages_text.insert(tk.END,
            "# Format: row,col row,col,... target operation (+ - * /)\n"
            "# Example: 0,0 0,1 3 +\n"
            "# Cells separated by space, then target number, then operator\n")

        algo_frame = tk.Frame(self)
        algo_frame.pack(pady=5)
        tk.Label(algo_frame, text="Choose Algorithm:").pack(side=tk.LEFT)
        self.algo_var = tk.StringVar(value="backtracking")
        tk.Radiobutton(algo_frame, text="Backtracking", variable=self.algo_var, value="backtracking").pack(side=tk.LEFT)
        tk.Radiobutton(algo_frame, text="Genetic Algorithm", variable=self.algo_var, value="genetic").pack(side=tk.LEFT)

        solve_button = tk.Button(self, text="Solve Puzzle", command=self.solve_puzzle, bg="#0077b6", fg="white", font=('Helvetica',12,'bold'))
        solve_button.pack(pady=10)

        self.output_text = tk.Text(self, height=10, width=50, state='disabled', bg="#f0f0f0", font=('Courier', 12))
        self.output_text.pack(pady=10)

    def parse_input(self):
        try:
            size = int(self.grid_size_entry.get())
            if size < 3 or size > 9:
                messagebox.showerror("Error", "Grid size must be between 3 and 9")
                return None, None
        except:
            messagebox.showerror("Error","Invalid grid size")
            return None, None
        cages = []
        covered = set()
        lines = self.cages_text.get("1.0", tk.END).strip().split('\n')
        for line in lines:
            line=line.strip()
            if not line or line.startswith("#"):
                continue
            parts=line.split()
            # last 2 parts are target and op
            if len(parts) < 3:
                messagebox.showerror("Error", f"Invalid cage line: {line}")
                return None, None
            *cells_str, target_str, op = parts
            try:
                target = int(target_str)
            except:
                messagebox.showerror("Error", f"Invalid target in line: {line}")
                return None, None
            cells = []
            for cell_str in cells_str:
                try:
                    r,c = map(int, cell_str.split(","))
                    if r <0 or r >= size or c<0 or c>= size:
                        raise ValueError()
                    if (r,c) in covered:
                        messagebox.showerror("Error", f"Cell {r},{c} covered in more than one cage")
                        return None, None
                    covered.add((r,c))
                    cells.append((r,c))
                except:
                    messagebox.showerror("Error", f"Invalid cell format in line: {line}")
                    return None, None
            if op not in ['+', '-', '*', '/']:
                messagebox.showerror("Error", f"Invalid operation in line: {line}")
                return None, None
            cages.append({'cells': cells, 'target': target, 'operation': op})
        if len(covered) != size*size:
            messagebox.showerror("Error", "Not all cells are covered exactly once by cages.")
            return None, None
        return size, cages

    def solve_puzzle(self):
        size, cages = self.parse_input()
        if size is None:
            return
        algo = self.algo_var.get()
        self.output_text.config(state='normal')
        self.output_text.delete('1.0', tk.END)
        if algo == "backtracking":
            solver = KenKenSolver(size, cages)
            self.output_text.insert(tk.END, "Solving with Backtracking...\n")
            self.update()
            start = time.time()
            solved = solver.solve_backtracking()
            elapsed = time.time() - start
            if solved:
                self.output_text.insert(tk.END, f"Solved in {elapsed:.3f} seconds.\n")
                self.output_text.insert(tk.END, solver.print_grid())
            else:
                self.output_text.insert(tk.END, "No solution found.\n")
        else:
            solver = GeneticKenKen(size, cages)
            self.output_text.insert(tk.END, "Solving with Genetic Algorithm...\n")
            self.update()
            start = time.time()
            solution, generations, success = solver.solve()
            elapsed = time.time() - start
            if success:
                self.output_text.insert(tk.END, f"Solved in {elapsed:.3f} seconds after {generations} generations.\n")
            else:
                self.output_text.insert(tk.END, f"No exact solution found after {generations} generations, best attempt:\n")
            for row in solution:
                self.output_text.insert(tk.END, " ".join(str(x) for x in row) + "\n")
        self.output_text.config(state='disabled')

if __name__ == "__main__":
    app = KenKenGUI()
    app.mainloop()
