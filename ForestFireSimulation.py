# -------------------------------------------
# SYMULACJA POŻARU LASU
# -------------------------------------------

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from tkinter import messagebox
import random
import tkinter as tk

# -------------------------------------------
# STAŁE I STANY KOMÓREK
# -------------------------------------------

GROUND = 0
TREE = 1
BURNING = 2
BURNED = 3
WATER = 4

# -------------------------------------------
# INICJALIZACJA SIATKI
# -------------------------------------------

def initialize_grid(size, tree_percentage):
    
    grid = np.random.choice([GROUND, TREE], size=(size, size), p=[1 - tree_percentage, tree_percentage])
    
    # Tworzenie rzek
    for _ in range(random.randint(2, 3)):
        river_start = np.random.randint(0, size)
        river_width = np.random.randint(2, 5)
        for i in range(size):
            offset = np.random.randint(-1, 3)
            river_start = max(0, min(size - river_width, river_start + offset))
            for j in range(river_start, river_start + river_width):
                grid[i, j] = WATER
    
    # Podpalenie kilku losowych drzew
    for _ in range(random.randint(5, 7)):
        x, y = np.random.randint(0, size, size=2)
        if grid[x, y] == TREE:
            grid[x, y] = BURNING
    
    return grid

# -------------------------------------------
# AKTUALIZACJA SIATKI
# -------------------------------------------

def update_grid(grid, probability, water_probability, storm_enabled, storm_probability):

    new_grid = grid.copy()
    
    for i in range(grid.shape[0]):
        for j in range(grid.shape[1]):
            if grid[i, j] == TREE:
                has_water = False
                for di in [-1, 0, 1]:
                    for dj in [-1, 0, 1]:
                        ni, nj = i + di, j + dj
                        if 0 <= ni < grid.shape[0] and 0 <= nj < grid.shape[1]:
                            if grid[ni, nj] == WATER:
                                has_water = True
                                break
                    if has_water:
                        break

                prob = water_probability if has_water else probability
                
                for di in [-1, 0, 1]:
                    for dj in [-1, 0, 1]:
                        ni, nj = i + di, j + dj
                        if 0 <= ni < grid.shape[0] and 0 <= nj < grid.shape[1]:
                            if grid[ni, nj] == BURNING:
                                if np.random.random() < prob:
                                    new_grid[i, j] = BURNING
                                    break

            elif grid[i, j] == BURNING:
                new_grid[i, j] = BURNED
    
    # Mechanizm burzy
    if storm_enabled:
        i, j = np.random.randint(0, grid.shape[0]), np.random.randint(0, grid.shape[1])
        if grid[i, j] == TREE and np.random.random() < storm_probability:
            new_grid[i, j] = BURNING
    
    return new_grid


# -------------------------------------------
# FUNKCJA GŁÓWNA SYMULACJI
# -------------------------------------------

def run_simulation(grid_size, tree_percentage, probability, water_probability, speed, storm_enabled, storm_probability):
    
    grid = initialize_grid(grid_size, tree_percentage)
    initial_trees = np.sum(grid == TREE)
    
    fig, ax = plt.subplots()  # Tworzymy wykres
    img = ax.imshow(grid, cmap=plt.cm.colors.ListedColormap(['brown', 'forestgreen', 'red', 'black', 'blue']), vmin=0, vmax=4)
    
    # Zbieramy dane o liczbie drzew
    live_trees_data = []  
    burned_trees_data = []
    
    prev_live_trees = -1
    prev_burned_trees = -1
    
    summary_shown = False
    
    def update(frames):
        nonlocal grid, prev_live_trees, prev_burned_trees, summary_shown

        grid = update_grid(grid, FIRE, WATER_PROBABILITY, STORM_ENABLED, STORM_PROBABILITY)
        img.set_data(grid)  # Aktualizuje obraz

        # Licze żywe i spalone drzewa
        remaining_trees, burned_trees = count_trees(grid)

        # Dodaje dane do wykresu
        live_trees_data.append(remaining_trees)
        burned_trees_data.append(burned_trees)

        # Sprawdzam, czy symulacja powinna się zakończyć
        if remaining_trees == prev_live_trees and burned_trees == prev_burned_trees and np.sum(grid == BURNING) == 0 and not summary_shown:
            summary_shown = True

            # Wyświetlam okno z podsumowaniem
            messagebox.showinfo(
                "Podsumowanie",
                f"Symulacja zakończona. Liczba drzew przestała się zmieniać.\n"
                f"Początkowa liczba drzew: {initial_trees}\n"
                f"Pozostałe żywe drzewa: {remaining_trees}\n"
                f"Spalone drzewa: {burned_trees}"
            )
            # Zapisuje wykres podsumowujący
            plot_summary(live_trees_data, burned_trees_data, initial_trees, remaining_trees, burned_trees)
            ani.event_source.stop()

        prev_live_trees = remaining_trees
        prev_burned_trees = burned_trees

        return img,

    ani = animation.FuncAnimation(fig, update, frames=(GRID_SIZE*2)+1, interval=speed, repeat=False, blit=False)
    plt.show()

# -------------------------------------------
# FUNKCJA LICZENIA DRZEW
# -------------------------------------------

def count_trees(grid):
    
    return np.sum(grid == TREE), np.sum(grid == BURNED)


# -------------------------------------------
# WYKRES PODSUMOWUJĄCY
# -------------------------------------------

def plot_summary(live_trees_data, burned_trees_data, initial_trees, remaining_trees, burned_trees):
    plt.figure()
    plt.plot(live_trees_data, label="Żywe drzewa")
    plt.plot(burned_trees_data, label="Spalone drzewa", linestyle="--")
    plt.axhline(y=initial_trees, color='g', linestyle=':', label=f'Początkowa liczba drzew: {initial_trees}')
    plt.axhline(y=remaining_trees, color='r', linestyle=':', label=f'Pozostałe żywe drzewa: {remaining_trees}')
    plt.axhline(y=burned_trees, color='b', linestyle=':', label=f'Spalone drzewa: {burned_trees}')
    plt.xlabel("Iteracja")
    plt.ylabel("Liczba drzew")
    plt.title("Ewolucja liczby drzew w czasie")
    plt.legend()
    
    plt.savefig("summary.png")
    
    plt.show()

# ============================
# USTAWIENIA DOMYŚLNE SYMULACJI
# ============================

GRID_SIZE = 75  # Rozmiar siatki
TREE_PERCENTAGE = .85  # Procent drzew w lesie
FIRE = 0.35  # Prawdopodobieństwo zapalenia drzewa
WATER_PROBABILITY = 0.1  # Prawdopodobieństwo zapalenia blisko wody
SPEED = 50  # Szybkość symulacji w milisekundach
STORM_ENABLED = True  # Czy burza jest włączona?
STORM_PROBABILITY = 0.01  # Prawdopodobieństwo samozapłonu drzewa podczas burzy

# ============================
# FUNKCJA TWORZĄCA INTERFEJS GUI
# ============================

def get_simulation_parameters():
    global GRID_SIZE, TREE_PERCENTAGE, FIRE, WATER_PROBABILITY, SPEED, STORM_ENABLED, STORM_PROBABILITY
    
    root = tk.Tk()
    root.title("Ustawienia symulacji pożaru lasu")
    
    tk.Label(root, text="Rozmiar siatki:").grid(row=0, column=0)
    size_entry = tk.Entry(root)
    size_entry.insert(0, str(GRID_SIZE))
    size_entry.grid(row=0, column=1)
    
    tk.Label(root, text="% drzew:").grid(row=1, column=0)
    tree_entry = tk.Entry(root)
    tree_entry.insert(0, str(TREE_PERCENTAGE))
    tree_entry.grid(row=1, column=1)
    
    tk.Label(root, text="Prawdopodobieństwo zapalenia:").grid(row=2, column=0)
    fire_entry = tk.Entry(root)
    fire_entry.insert(0, str(FIRE))
    fire_entry.grid(row=2, column=1)
    
    tk.Label(root, text="Prawdopodobieństwo przy wodzie:").grid(row=3, column=0)
    water_prob_entry = tk.Entry(root)
    water_prob_entry.insert(0, str(WATER_PROBABILITY))
    water_prob_entry.grid(row=3, column=1)
    
    tk.Label(root, text="Czas między klatkami (ms):").grid(row=4, column=0)
    speed_entry = tk.Entry(root)
    speed_entry.insert(0, str(SPEED))
    speed_entry.grid(row=4, column=1)
    
    # Sekcja burzy
    storm_var = tk.BooleanVar(value=STORM_ENABLED)
    tk.Label(root, text="Burza (samozapłon):").grid(row=5, column=0)
    storm_check = tk.Checkbutton(root, variable=storm_var)
    storm_check.grid(row=5, column=1)
    
    tk.Label(root, text="Prawdopodobieństwo samozapłonu:").grid(row=6, column=0)
    storm_prob_entry = tk.Entry(root)
    storm_prob_entry.insert(0, str(STORM_PROBABILITY))
    storm_prob_entry.grid(row=6, column=1)
    
    # ============================
    # FUNKCJA URUCHAMIAJĄCA SYMULACJĘ
    # ============================
    
    def start_simulation():
        global GRID_SIZE, TREE_PERCENTAGE, FIRE, WATER_PROBABILITY, SPEED, STORM_ENABLED, STORM_PROBABILITY
        
        GRID_SIZE = int(size_entry.get())
        TREE_PERCENTAGE = float(tree_entry.get())
        FIRE = float(fire_entry.get())
        WATER_PROBABILITY = float(water_prob_entry.get())
        SPEED = int(speed_entry.get())
        STORM_ENABLED = storm_var.get()
        STORM_PROBABILITY = float(storm_prob_entry.get())
        
        root.destroy()
        run_simulation(GRID_SIZE, TREE_PERCENTAGE, FIRE, WATER_PROBABILITY, SPEED, STORM_ENABLED, STORM_PROBABILITY)
    
    tk.Button(root, text="Start", command=start_simulation).grid(row=7, column=0, columnspan=2)
    
    root.mainloop()

get_simulation_parameters()