import tkinter as tk
from tkinter import ttk, messagebox
import random
import numpy as np
from itertools import combinations
import time

class KenKenSolver:
    def __init__(self, root):
        self.root = root
        self.root.title("KenKen Puzzle Solver")
        self.root.geometry("800x700")
        
   
        self.algorithm = tk.StringVar(value="backtracking")
        
     
        self.create_widgets()
        

        self.solution_time = 0
        self.generation_count = 0
    
    def create_widgets(self):
     
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
       
        control_frame = ttk.LabelFrame(main_frame, text="Controls")
        control_frame.pack(fill=tk.X, padx=5, pady=5)
        
        
        ttk.Label(control_frame, text="Grid Size:").grid(row=0, column=0, padx=5, pady=5)
        self.grid_size = ttk.Combobox(control_frame, values=[str(i) for i in range(3, 10)], width=5)
        self.grid_size.grid(row=0, column=1, padx=5, pady=5)
        self.grid_size.set("4")
        
        
        ttk.Label(control_frame, text="Algorithm:").grid(row=0, column=2, padx=5, pady=5)
        ttk.Radiobutton(control_frame, text="Backtracking", variable=self.algorithm, 
                        value="backtracking").grid(row=0, column=3, padx=5, pady=5)
        ttk.Radiobutton(control_frame, text="Genetic Algorithm", variable=self.algorithm, 
                        value="genetic").grid(row=0, column=4, padx=5, pady=5)
        
        
        self.ga_params_frame = ttk.Frame(control_frame)
        self.ga_params_frame.grid(row=1, column=0, columnspan=5, sticky="ew")
        
        ttk.Label(self.ga_params_frame, text="Population:").grid(row=0, column=0, padx=5)
        self.population_size = ttk.Entry(self.ga_params_frame, width=5)
        self.population_size.grid(row=0, column=1, padx=5)
        self.population_size.insert(0, "100")
        
        ttk.Label(self.ga_params_frame, text="Generations:").grid(row=0, column=2, padx=5)
        self.max_generations = ttk.Entry(self.ga_params_frame, width=5)
        self.max_generations.grid(row=0, column=3, padx=5)
        self.max_generations.insert(0, "1000")
        
        ttk.Label(self.ga_params_frame, text="Mutation Rate:").grid(row=0, column=4, padx=5)
        self.mutation_rate = ttk.Entry(self.ga_params_frame, width=5)
        self.mutation_rate.grid(row=0, column=5, padx=5)
        self.mutation_rate.insert(0, "0.1")
        
     
        cage_frame = ttk.LabelFrame(main_frame, text="Define Cages (Cells as 'row,col' pairs separated by spaces)")
        cage_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        
        self.cage_entries = []
        for i in range(5): 
            self.add_cage_row(cage_frame, i)
      
        ttk.Button(cage_frame, text="+ Add Cage", command=lambda: self.add_cage_row(cage_frame, len(self.cage_entries))).grid(
            row=len(self.cage_entries)+1, column=0, columnspan=3, pady=5)
      
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Button(button_frame, text="Solve Puzzle", command=self.solve_puzzle).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Reset", command=self.reset).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Generate Random Puzzle", command=self.generate_random_puzzle).pack(side=tk.LEFT, padx=5)
        
        
        solution_frame = ttk.LabelFrame(main_frame, text="Solution")
        solution_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.solution_display = ttk.Frame(solution_frame)
        self.solution_display.pack(fill=tk.BOTH, expand=True)
        
        self.stats_label = ttk.Label(solution_frame, text="")
        self.stats_label.pack()
    
    def add_cage_row(self, parent_frame, row_idx):
        cells = ttk.Entry(parent_frame, width=30)
        target = ttk.Entry(parent_frame, width=5)
        operation = ttk.Combobox(parent_frame, values=["+", "-", "*", "/"], width=3)
        
        cells.grid(row=row_idx+1, column=0, padx=5, pady=2)
        target.grid(row=row_idx+1, column=1, padx=5, pady=2)
        operation.grid(row=row_idx+1, column=2, padx=5, pady=2)
        
        self.cage_entries.append((cells, target, operation))
    
    def solve_puzzle(self):
        try:
            size = int(self.grid_size.get())
            cages = self.parse_cages(size)
            
            if not cages:
                raise ValueError("No cages defined")
            
            start_time = time.time()
            
            if self.algorithm.get() == "backtracking":
                solver = BacktrackingSolver(size, cages)
                solution = solver.solve()
                self.solution_time = time.time() - start_time
                self.generation_count = 0
            else:
                population_size = int(self.population_size.get())
                max_generations = int(self.max_generations.get())
                mutation_rate = float(self.mutation_rate.get())
                
                solver = GeneticSolver(size, cages, population_size, max_generations, mutation_rate)
                solution, generations = solver.solve()
                self.solution_time = time.time() - start_time
                self.generation_count = generations
            
            if solution:
                self.display_solution(solution)
                stats_text = f"Solution found in {self.solution_time:.2f} seconds"
                if self.algorithm.get() == "genetic":
                    stats_text += f" | Generations: {self.generation_count}"
                self.stats_label.config(text=stats_text)
            else:
                self.clear_solution()
                self.stats_label.config(text="No solution found")
        
        except Exception as e:
            messagebox.showerror("Error", str(e))
    
    def parse_cages(self, size):
        cages = []
        for cells_entry, target_entry, op_entry in self.cage_entries:
            cells_text = cells_entry.get()
            target_text = target_entry.get()
            op_text = op_entry.get()
            
            if cells_text and target_text and op_text:
           
                cells = []
                for cell in cells_text.split():
                    try:
                        row, col = map(int, cell.split(','))
                        if row >= size or col >= size or row < 0 or col < 0:
                            raise ValueError(f"Cell coordinates out of range: {row},{col}")
                        cells.append((row, col))
                    except:
                        raise ValueError(f"Invalid cell format: {cell}. Use 'row,col' format.")
                
                
                try:
                    target = int(target_text)
                except:
                    raise ValueError(f"Invalid target value: {target_text}")
                
                
                if op_text not in ["+", "-", "*", "/"]:
                    raise ValueError(f"Invalid operation: {op_text}")
                
                cages.append((cells, target, op_text))
        return cages
    
    def display_solution(self, solution):
        self.clear_solution()
        
        for i in range(len(solution)):
            for j in range(len(solution[i])):
                ttk.Label(self.solution_display, text=str(solution[i][j]), 
                         borderwidth=1, relief="solid", width=3, 
                         anchor="center").grid(row=i, column=j, padx=2, pady=2)
    
    def clear_solution(self):
        for widget in self.solution_display.winfo_children():
            widget.destroy()
    
    def reset(self):
        for cells, target, op in self.cage_entries:
            cells.delete(0, tk.END)
            target.delete(0, tk.END)
            op.set("")
        self.clear_solution()
        self.stats_label.config(text="")
    
    def generate_random_puzzle(self):
        try:
            size = int(self.grid_size.get())
            self.reset()
            
         
            solution = self.generate_latin_square(size)
            
           
            all_cells = [(i, j) for i in range(size) for j in range(size)]
            random.shuffle(all_cells)
            
            cages = []
            operations = ["+", "-", "*", "/"]
            
            while all_cells:
                cage_size = random.randint(1, min(3, len(all_cells)))
                cage_cells = all_cells[:cage_size]
                all_cells = all_cells[cage_size:]
                
                op = random.choice(operations)
                cage_values = [solution[r][c] for r, c in cage_cells]
                
                if op == "+":
                    target = sum(cage_values)
                elif op == "*":
                    target = 1
                    for v in cage_values:
                        target *= v
                elif op == "-":
                    if len(cage_values) != 2:
                        continue  
                    target = abs(cage_values[0] - cage_values[1])
                elif op == "/":
                    if len(cage_values) != 2:
                        continue  
                    a, b = cage_values[0], cage_values[1]
                    if a % b == 0:
                        target = a // b
                    elif b % a == 0:
                        target = b // a
                    else:
                        continue 
                
                cages.append((cage_cells, target, op))
            
            
            for i, (cells, target, op) in enumerate(cages):
                if i >= len(self.cage_entries):
                    self.add_cage_row(self.cage_entries[0][0].master, len(self.cage_entries))
                
                cells_str = " ".join(f"{r},{c}" for r, c in cells)
                self.cage_entries[i][0].delete(0, tk.END)
                self.cage_entries[i][0].insert(0, cells_str)
                self.cage_entries[i][1].delete(0, tk.END)
                self.cage_entries[i][1].insert(0, str(target))
                self.cage_entries[i][2].set(op)
        
        except Exception as e:
            messagebox.showerror("Error", str(e))
    
    def generate_latin_square(self, size):
      
        base = list(range(1, size+1))
        square = []
        for i in range(size):
            row = base[i:] + base[:i]
            square.append(row)
        return square

class BacktrackingSolver:
    def __init__(self, size, cages):
        self.size = size
        self.cages = cages
        self.grid = [[0 for _ in range(size)] for _ in range(size)]
        self.solution = None
    
    def solve(self):
        self.backtrack(0, 0)
        return self.solution
    
    def backtrack(self, row, col):
        if row == self.size:
            if self.check_all_cages():
                self.solution = [row[:] for row in self.grid]
            return
        
        next_row, next_col = (row, col + 1) if col < self.size - 1 else (row + 1, 0)
        
        for num in range(1, self.size + 1):
            if self.is_valid(row, col, num):
                self.grid[row][col] = num
                self.backtrack(next_row, next_col)
                if self.solution:
                    return
                self.grid[row][col] = 0
    
    def is_valid(self, row, col, num):
        
        for i in range(self.size):
            if (self.grid[row][i] == num and i != col) or (self.grid[i][col] == num and i != row):
                return False
        
       
        for cage in self.cages:
            cells, target, op = cage
            if (row, col) in cells:
                
                filled_values = []
                all_filled = True
                
                for r, c in cells:
                    if r == row and c == col:
                        filled_values.append(num)
                    else:
                        if self.grid[r][c] == 0:
                            all_filled = False
                            break
                        filled_values.append(self.grid[r][c])
                
                if all_filled and not self.check_cage(filled_values, target, op):
                    return False
        
        return True
    
    def check_all_cages(self):
        for cage in self.cages:
            cells, target, op = cage
            values = [self.grid[r][c] for r, c in cells]
            
            if not self.check_cage(values, target, op):
                return False
        return True
    
    @staticmethod
    def check_cage(values, target, op):
        if op == "+":
            return sum(values) == target
        elif op == "*":
            product = 1
            for v in values:
                product *= v
            return product == target
        elif op == "-":
            return abs(values[0] - values[1]) == target
        elif op == "/":
            a, b = values[0], values[1]
            return (a / b == target) or (b / a == target)
        return False

class GeneticSolver:
    def __init__(self, size, cages, population_size=100, max_generations=1000, mutation_rate=0.1):
        self.size = size
        self.cages = cages
        self.population_size = population_size
        self.max_generations = max_generations
        self.mutation_rate = mutation_rate
        self.best_fitness = float('inf')
        self.best_individual = None
    
    def solve(self):
        population = self.initialize_population()
        
        for generation in range(self.max_generations):
         
            fitness_scores = [self.fitness(ind) for ind in population]
            
        
            min_fitness = min(fitness_scores)
            if min_fitness == 0:
                idx = fitness_scores.index(min_fitness)
                return population[idx], generation + 1
            

            current_best_idx = fitness_scores.index(min(fitness_scores))
            if fitness_scores[current_best_idx] < self.best_fitness:
                self.best_fitness = fitness_scores[current_best_idx]
                self.best_individual = [row[:] for row in population[current_best_idx]]
            
           
            selected = self.selection(population, fitness_scores)
            
            
            offspring = []
            for i in range(0, len(selected), 2):
                if i + 1 < len(selected):
                    child1, child2 = self.crossover(selected[i], selected[i+1])
                    offspring.extend([child1, child2])
            
            
            for i in range(len(offspring)):
                if random.random() < self.mutation_rate:
                    offspring[i] = self.mutate(offspring[i])
            
            
            population = self.create_new_population(population, offspring)
        
        return self.best_individual, self.max_generations
    
    def initialize_population(self):
        population = []
        for _ in range(self.population_size):
            individual = []
            for _ in range(self.size):
                row = list(range(1, self.size + 1))
                random.shuffle(row)
                individual.append(row)
            population.append(individual)
        return population
    
    def fitness(self, individual):
        fitness = 0
        
        
        for col in range(self.size):
            column = [individual[row][col] for row in range(self.size)]
            unique = set(column)
            fitness += (len(column) - len(unique)) * 10  

        for cage in self.cages:
            cells, target, op = cage
            values = [individual[r][c] for r, c in cells]
            
            if op == "+":
                fitness += abs(sum(values) - target)
            elif op == "*":
                product = 1
                for v in values:
                    product *= v
                fitness += abs(product - target)
            elif op == "-":
                fitness += abs(abs(values[0] - values[1]) - target)
            elif op == "/":
                a, b = values[0], values[1]
                if a % b == 0:
                    fitness += abs((a // b) - target)
                elif b % a == 0:
                    fitness += abs((b // a) - target)
                else:
                    fitness += 10  
        
        return fitness
    
    def selection(self, population, fitness_scores):
        
        selected = []
        for _ in range(len(population)):
           
            candidates = random.sample(list(zip(population, fitness_scores)), 4)
            
            winner = min(candidates, key=lambda x: x[1])[0]
            selected.append(winner)
        return selected
    
    def crossover(self, parent1, parent2):
        
        point = random.randint(1, self.size - 1)
        child1 = parent1[:point] + parent2[point:]
        child2 = parent2[:point] + parent1[point:]
        return child1, child2
    
    def mutate(self, individual):
       
        mutated = [row[:] for row in individual]
        row = random.randint(0, self.size - 1)
        col1, col2 = random.sample(range(self.size), 2)
        mutated[row][col1], mutated[row][col2] = mutated[row][col2], mutated[row][col1]
        return mutated
    
    def create_new_population(self, old_population, offspring):
       
        combined = old_population + offspring
        combined_fitness = [self.fitness(ind) for ind in combined]
        
        
        sorted_combined = sorted(zip(combined, combined_fitness), key=lambda x: x[1])
        new_population = [ind for ind, fit in sorted_combined[:self.population_size]]
        
        return new_population

if __name__ == "__main__":
    root = tk.Tk()
    app = KenKenSolver(root)
    root.mainloop()