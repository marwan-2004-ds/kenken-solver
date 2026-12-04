import tkinter as tk
from tkinter import messagebox
import numpy as np
import random

class KenKenSolver:
    def __init__(self, size, cages):
        self.size = size
        self.cages = cages

    def random_solution(self):
        base = list(range(1, self.size + 1))
        grid = np.zeros((self.size, self.size), dtype=int)
        for i in range(self.size):
            grid[i] = random.sample(base, self.size)
        return grid

    def evaluate_solution(self, solution):
        score = 0
        for i in range(self.size):
            if len(set(solution[i])) == self.size:
                score += 1
            if len(set(solution[:, i])) == self.size:
                score += 1
        for cells, op, target in self.cages:
            values = [solution[r, c] for r, c in cells]
            if self.evaluate_cage(values, op, target):
                score += 2
        return score

    def evaluate_cage(self, values, op, target):
        if op == '+':
            return sum(values) == target
        if op == '-':
            return abs(values[0] - values[1]) == target if len(values) == 2 else False
        if op == '*':
            result = 1
            for v in values:
                result *= v
            return result == target
        if op == '/':
            return (values[0] / values[1] == target or values[1] / values[0] == target) if len(values) == 2 else False
        if op == '=':
            return values[0] == target and len(values) == 1
        return False

    def crossover(self, p1, p2):
        child = np.copy(p1)
        for i in range(self.size):
            if random.random() > 0.5:
                child[i] = p2[i]
        return child

    def mutate(self, solution):
        row = random.randint(0, self.size - 1)
        c1, c2 = random.sample(range(self.size), 2)
        solution[row, c1], solution[row, c2] = solution[row, c2], solution[row, c1]
        return solution

    def initialize_population(self, n):
        return [self.random_solution() for _ in range(n)]

    def evolve_population(self, pop):
        pop = sorted(pop, key=self.evaluate_solution, reverse=True)
        next_gen = pop[:len(pop)//2]
        while len(next_gen) < len(pop):
            p1, p2 = random.sample(next_gen, 2)
            child = self.crossover(p1, p2)
            child = self.mutate(child)
            next_gen.append(child)
        return next_gen

    def get_best_solution(self, pop):
        return max(pop, key=self.evaluate_solution)

    def genetic_algorithm(self, pop_size, generations):
        pop = self.initialize_population(pop_size)
        for _ in range(generations):
            pop = self.evolve_population(pop)
        return self.get_best_solution(pop)

    def backtrack(self, grid=None, r=0, c=0):
        if grid is None:
            grid = np.zeros((self.size, self.size), dtype=int)
        if r == self.size:
            return grid if self.evaluate_solution(grid) == (self.size * 2 + len(self.cages) * 2) else None
        if c == self.size:
            return self.backtrack(grid, r + 1, 0)
        for num in range(1, self.size + 1):
            grid[r, c] = num
            if len(set(grid[r, :c + 1])) == c + 1 and len(set(grid[:r + 1, c])) == r + 1:
                res = self.backtrack(grid.copy(), r, c + 1)
                if res is not None:
                    return res
        return None

class KenKenApp:
    def __init__(self, root):
        self.root = root
        self.root.title("KenKen Solver")
        tk.Label(root, text="Grid Size:").pack()
        self.size_entry = tk.Entry(root)
        self.size_entry.pack()
        self.cage_frame = tk.Frame(root)
        self.cage_frame.pack()
        tk.Button(root, text="Add Cage", command=self.add_cage).pack()

        # Buttons for selecting the algorithm
        tk.Button(root, text="Solve with Genetic Algorithm", command=self.solve_genetic).pack()
        tk.Button(root, text="Solve with Backtracking", command=self.solve_backtracking).pack()

        self.result_text = tk.Text(root, height=10, width=40)
        self.result_text.pack()
        self.cages = []

    def add_cage(self):
        win = tk.Toplevel(self.root)
        tk.Label(win, text="Target:").grid(row=0, column=0)
        target_entry = tk.Entry(win)
        target_entry.grid(row=0, column=1)
        tk.Label(win, text="Op (+ - * / =):").grid(row=1, column=0)
        op_entry = tk.Entry(win)
        op_entry.grid(row=1, column=1)
        tk.Label(win, text="Cells (0,0 0,1):").grid(row=2, column=0)
        cells_entry = tk.Entry(win)
        cells_entry.grid(row=2, column=1)

        def save_cage():
            try:
                t = int(target_entry.get())
                op = op_entry.get()
                cells = [tuple(map(int, p.split(','))) for p in cells_entry.get().split()]
                self.cages.append((cells, op, t))
                win.destroy()
            except:
                messagebox.showerror("Error", "Invalid input")

        tk.Button(win, text="Save", command=save_cage).grid(row=3, columnspan=2)

    def solve_genetic(self):
        try:
            size = int(self.size_entry.get())
            solver = KenKenSolver(size, self.cages)
            res = solver.genetic_algorithm(30, 100)
            self.result_text.delete("1.0", tk.END)
            if solver.evaluate_solution(res) < size * 2 + len(self.cages) * 2:
                res = solver.backtrack()
            if res is None:
                self.result_text.insert(tk.END, "No solution found")
            else:
                self.result_text.insert(tk.END, "\n".join(" ".join(map(str, row)) for row in res))
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def solve_backtracking(self):
        try:
            size = int(self.size_entry.get())
            solver = KenKenSolver(size, self.cages)
            res = solver.backtrack()
            self.result_text.delete("1.0", tk.END)
            if res is None:
                self.result_text.insert(tk.END, "No solution found")
            else:
                self.result_text.insert(tk.END, "\n".join(" ".join(map(str, row)) for row in res))
        except Exception as e:
            messagebox.showerror("Error", str(e))

if __name__ == "__main__":
    root = tk.Tk()
    app = KenKenApp(root)
    root.mainloop()
