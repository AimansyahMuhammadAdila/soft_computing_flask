# app.py (FINAL) — menjaga Tugas 1..3, memperbaiki Tugas 4 + grafik Best vs Avg
from flask import Flask, render_template, request
import random
import numpy as np
import math

app = Flask(__name__)

# make enumerate available in templates (fix for jinja enumerate undefined)
app.jinja_env.globals['enumerate'] = enumerate

# ===============================
# 1️⃣ FUNGSI KEANGGOTAAN (TUGAS 2)
# ===============================
def dingin(x):
    if x <= 20: return 1
    elif 20 < x <= 25: return (25 - x) / 5
    else: return 0

def normal(x):
    if 20 <= x <= 35: return (x - 20) / 15
    elif 35 < x <= 50: return (50 - x) / 15
    else: return 0

def panas(x):
    if 40 <= x <= 70: return (x - 40) / 30
    elif 70 < x <= 100: return 1
    else: return 0

def lembab_rendah(x):
    if x <= 30: return 1
    elif 30 < x <= 40: return (40 - x) / 10
    else: return 0

def lembab_sedang(x):
    if 30 <= x <= 50: return (x - 30) / 20
    elif 50 < x <= 70: return (70 - x) / 20
    else: return 0

def lembab_tinggi(x):
    if 60 <= x <= 80: return (x - 60) / 20
    elif 80 < x <= 100: return 1
    else: return 0

# ===============================
# 2️⃣ RULE BASE (Sugeno)
# ===============================
rules = [
    {"suhu": dingin, "kelembapan": lembab_rendah, "z": 20},
    {"suhu": normal, "kelembapan": lembab_sedang, "z": 60},
    {"suhu": panas, "kelembapan": lembab_tinggi, "z": 90},
]

def fuzzy_sugeno(suhu, kelembapan):
    numerator = 0
    denominator = 0
    details = []

    for i, rule in enumerate(rules, start=1):
        mu_suhu = rule["suhu"](suhu)
        mu_lembap = rule["kelembapan"](kelembapan)
        alpha = min(mu_suhu, mu_lembap)
        z = rule["z"]

        numerator += alpha * z
        denominator += alpha

        details.append({
            "rule": i,
            "μ_suhu": round(mu_suhu, 3),
            "μ_lembap": round(mu_lembap, 3),
            "α": round(alpha, 3),
            "z": z
        })

    hasil = numerator / denominator if denominator != 0 else 0
    return hasil, details

def chart_data():
    x = list(range(0, 101))
    data = {
        "labels": x,
        "datasets": [
            {"label": "Dingin", "data": [dingin(i) for i in x], "borderColor": "#2196F3", "fill": False},
            {"label": "Normal", "data": [normal(i) for i in x], "borderColor": "#FFC107", "fill": False},
            {"label": "Panas", "data": [panas(i) for i in x], "borderColor": "#E91E63", "fill": False},
        ]
    }
    return data

# ===============================
# 3️⃣ DATA KNAPSACK (TUGAS 3)
# ===============================
items_data = {
    'A': {'weight': 7, 'value': 5},
    'B': {'weight': 2, 'value': 4},
    'C': {'weight': 1, 'value': 7},
    'D': {'weight': 9, 'value': 2}
}
capacity = 15
item_list = list(items_data.keys())
n_items = len(item_list)

# ===============================
# 4️⃣ FUNGSI GENETIKA KNAPSACK
# ===============================
def decode(chromosome):
    total_weight = 0
    total_value = 0
    chosen_items = []
    for gene, name in zip(chromosome, item_list):
        if gene == 1:
            total_weight += items_data[name]['weight']
            total_value += items_data[name]['value']
            chosen_items.append(name)
    return chosen_items, total_weight, total_value

def fitness(chromosome):
    _, total_weight, total_value = decode(chromosome)
    return total_value if total_weight <= capacity else 0

def roulette_selection(population, fitnesses):
    total_fit = sum(fitnesses)
    if total_fit == 0:
        return random.choice(population)
    pick = random.uniform(0, total_fit)
    current = 0
    for chrom, fit in zip(population, fitnesses):
        current += fit
        if current >= pick:
            return chrom
    return population[-1]

def crossover(p1, p2):
    point = random.randint(1, len(p1) - 1)
    return p1[:point] + p2[point:], p2[:point] + p1[point:]

def mutate(chromosome, mutation_rate=0.1):
    return [1 - g if random.random() < mutation_rate else g for g in chromosome]

def genetic_algorithm(pop_size=10, generations=10, crossover_rate=0.8, mutation_rate=0.1, elitism=True, seed=42):
    random.seed(seed)
    population = [[random.randint(0,1) for _ in range(n_items)] for _ in range(pop_size)]
    history = []

    for gen in range(generations):
        fitnesses = [fitness(ch) for ch in population]
        best_index = fitnesses.index(max(fitnesses))
        best_chrom = population[best_index]
        chosen, w, v = decode(best_chrom)
        best_fit = fitnesses[best_index]

        history.append({
            'generation': gen + 1,
            'chromosome': best_chrom,
            'items': chosen,
            'weight': w,
            'value': v,
            'fitness': best_fit
        })

        new_population = []
        if elitism:
            new_population.append(best_chrom)

        while len(new_population) < pop_size:
            p1 = roulette_selection(population, fitnesses)
            p2 = roulette_selection(population, fitnesses)
            if random.random() < crossover_rate:
                c1, c2 = crossover(p1, p2)
            else:
                c1, c2 = p1[:], p2[:]
            c1 = mutate(c1, mutation_rate)
            c2 = mutate(c2, mutation_rate)
            new_population.extend([c1, c2])

        population = new_population[:pop_size]

    fitnesses = [fitness(ch) for ch in population]
    best_index = fitnesses.index(max(fitnesses))
    best_chrom = population[best_index]
    chosen, w, v = decode(best_chrom)

    final_result = {
        'chromosome': best_chrom,
        'items': chosen,
        'weight': w,
        'value': v,
        'fitness': fitness(best_chrom)
    }

    return history, final_result

# ===============================
# 5️⃣ ROUTE FLASK TUGAS2 & TUGAS3
# ===============================
@app.route("/")
def beranda():
    return render_template("tugas1.html")

@app.route("/tugas2", methods=["GET", "POST"])
def tugas2():
    if request.method == "POST":
        suhu = float(request.form.get("suhu", 0))
        kelembapan = float(request.form.get("kelembapan", 0))
        hasil, details = fuzzy_sugeno(suhu, kelembapan)

        chart_output = {
            "labels": [f"Rule {d['rule']}" for d in details],
            "datasets": [{
                "label": "Aktivasi Rule (α)",
                "data": [d["α"] for d in details],
                "backgroundColor": ["#42A5F5", "#FFB300", "#EF5350"]
            }]
        }

        return render_template(
            "tugas2.html",
            suhu=suhu,
            kelembapan=kelembapan,
            hasil=hasil,
            chart_fuzzy=chart_data(),
            chart_output=chart_output,
            details=details
        )

    return render_template("tugas2.html")

@app.route("/tugas3", methods=["GET", "POST"])
def tugas3():
    if request.method == "POST":
        pop_size = int(request.form.get("pop_size", 8))
        generations = int(request.form.get("generations", 8))
        crossover_rate = float(request.form.get("crossover_rate", 0.8))
        mutation_rate = float(request.form.get("mutation_rate", 0.1))
        seed = int(request.form.get("seed", 42))

        history, final_result = genetic_algorithm(
            pop_size=pop_size,
            generations=generations,
            crossover_rate=crossover_rate,
            mutation_rate=mutation_rate,
            elitism=True,
            seed=seed
        )

        chart_data_ga = {
            "labels": [h['generation'] for h in history],
            "datasets": [{
                "label": "Best Fitness per Generation",
                "data": [h['fitness'] for h in history],
                "borderColor": "#42A5F5",
                "backgroundColor": "rgba(66, 165, 245, 0.1)",
                "fill": True,
                "tension": 0.4
            }]
        }

        return render_template(
            "tugas3.html",
            barang=items_data,
            capacity=capacity,
            pop_size=pop_size,
            generations=generations,
            crossover_rate=crossover_rate,
            mutation_rate=mutation_rate,
            seed=seed,
            history=history,
            final_result=final_result,
            chart_data=chart_data_ga
        )

    return render_template("tugas3.html", barang=items_data, capacity=capacity)

# ===============================
# 6️⃣ ALGORITMA GENETIKA TSP
# ===============================
cities_tsp = ['A', 'B', 'C', 'D', 'E']
dist_matrix = np.array([
    [0, 10, 15, 20, 25],
    [10, 0, 35, 25, 30],
    [15, 35, 0, 30, 20],
    [20, 25, 30, 0, 15],
    [25, 30, 20, 15, 0]
], dtype=float)

def total_distance(route, dist_mat=dist_matrix):
    """Total distance including return to start."""
    dist = 0.0
    for i in range(len(route)):
        a = route[i]
        b = route[(i + 1) % len(route)]
        dist += dist_mat[a, b]
    return dist

def create_population(pop_size, n_cities, seed=None):
    if seed is not None:
        random.seed(seed)
    population = []
    base = list(range(n_cities))
    for _ in range(pop_size):
        ind = base[:]
        random.shuffle(ind)
        population.append(ind)
    return population

def tournament_selection(population, fitnesses, k=3):
    # fitnesses expected to be list aligned with population (higher better)
    selected = random.sample(list(zip(population, fitnesses)), k)
    selected.sort(key=lambda x: x[1], reverse=True)
    return [x for x in selected[0][0]]  # return a shallow copy

def order_crossover(p1, p2):
    size = len(p1)
    a, b = sorted(random.sample(range(size), 2))
    child = [-1] * size
    child[a:b+1] = p1[a:b+1]
    p2_idx = 0
    for i in range(size):
        if child[i] == -1:
            while p2[p2_idx] in child:
                p2_idx += 1
            child[i] = p2[p2_idx]
    return child

def swap_mutation(individual, mutation_rate):
    ind = individual[:]
    for i in range(len(ind)):
        if random.random() < mutation_rate:
            j = random.randint(0, len(ind)-1)
            ind[i], ind[j] = ind[j], ind[i]
    return ind

def ga_tsp(pop_size=50, generations=200, crossover_rate=0.8, mutation_rate=0.02, elitism=True, seed=42):
    """
    GA for TSP returning history (per generation) and final_result.
    history entries include: generation, best_route_idx, best_route_names, best_distance, avg_distance
    """
    random.seed(seed)
    n_cities = len(cities_tsp)
    population = create_population(pop_size, n_cities, seed)
    history = []

    best_overall = None
    best_overall_dist = float('inf')

    for gen in range(1, generations + 1):
        distances = [total_distance(ind) for ind in population]
        avg_dist = sum(distances) / len(distances)
        gen_best_idx = int(np.argmin(distances))
        gen_best_route = population[gen_best_idx][:]
        gen_best_dist = distances[gen_best_idx]

        # update overall best
        if gen_best_dist < best_overall_dist:
            best_overall_dist = gen_best_dist
            best_overall = gen_best_route[:]

        history.append({
            'generation': gen,
            'best_route_idx': gen_best_route,
            'best_route_names': [cities_tsp[i] for i in gen_best_route],
            'best_distance': round(gen_best_dist, 6),
            'avg_distance': round(avg_dist, 6)
        })

        # build next generation
        new_pop = []
        if elitism:
            new_pop.append(gen_best_route[:])

        # build mating pool selection using fitness = 1/(distance+eps)
        fitnesses = [1.0 / (d + 1e-9) for d in distances]

        while len(new_pop) < pop_size:
            parent1 = tournament_selection(population, fitnesses, k=3)
            parent2 = tournament_selection(population, fitnesses, k=3)
            if random.random() < crossover_rate:
                child1 = order_crossover(parent1, parent2)
                child2 = order_crossover(parent2, parent1)
            else:
                child1 = parent1[:]
                child2 = parent2[:]
            child1 = swap_mutation(child1, mutation_rate)
            child2 = swap_mutation(child2, mutation_rate)
            new_pop.extend([child1, child2])

        population = new_pop[:pop_size]

    # final best
    if best_overall is None:  # should not happen but safe fallback
        distances = [total_distance(ind) for ind in population]
        best_idx = int(np.argmin(distances))
        best_overall = population[best_idx][:]
        best_overall_dist = distances[best_idx]

    final_result = {
        'best_route_idx': best_overall,
        'best_route_names': [cities_tsp[i] for i in best_overall],
        'best_distance': round(best_overall_dist, 6)
    }

    return history, final_result

# ===============================
# 7️⃣ ROUTE GA TSP (TUGAS 4)
# ===============================
@app.route("/tugas4", methods=["GET", "POST"])
def tugas4():
    defaults = {
        'pop_size': 50,
        'generations': 200,
        'crossover_rate': 0.8,
        'mutation_rate': 0.02,
        'elitism': True,
        'seed': 42
    }

    if request.method == "POST":
        pop_size = int(request.form.get("pop_size", defaults['pop_size']))
        generations = int(request.form.get("generations", defaults['generations']))
        crossover_rate = float(request.form.get("pc", defaults['crossover_rate']))
        mutation_rate = float(request.form.get("pm", defaults['mutation_rate']))
        seed = int(request.form.get("seed", defaults['seed']))
        elitism = bool(int(request.form.get("elite", 1)))

        history, final_result = ga_tsp(
            pop_size=pop_size,
            generations=generations,
            crossover_rate=crossover_rate,
            mutation_rate=mutation_rate,
            elitism=elitism,
            seed=seed
        )

        generation_labels = [h['generation'] for h in history]
        history_best = [h['best_distance'] for h in history]
        history_avg = [h['avg_distance'] for h in history]

        params = {
            'POP_SIZE': pop_size,
            'GENERATIONS': generations,
            'PC': crossover_rate,
            'PM': mutation_rate,
            'ELITE_SIZE': 1 if elitism else 0,
            'SEED': seed
        }

        return render_template(
            "tugas4.html",
            cities=cities_tsp,
            dist_matrix=dist_matrix.tolist(),
            params=params,
            best_route=final_result['best_route_names'],
            best_dist=final_result['best_distance'],
            history_best=history_best,
            history_avg=history_avg,
            generation_labels=generation_labels
        )

    # GET
    params = {
        'POP_SIZE': defaults['pop_size'],
        'GENERATIONS': defaults['generations'],
        'PC': defaults['crossover_rate'],
        'PM': defaults['mutation_rate'],
        'ELITE_SIZE': 1 if defaults['elitism'] else 0,
        'SEED': defaults['seed']
    }
    return render_template(
        "tugas4.html",
        cities=cities_tsp,
        dist_matrix=dist_matrix.tolist(),
        params=params,
        best_route=None,
        best_dist=None,
        history_best=[],
        history_avg=[],
        generation_labels=[]
    )


# ===============================
# 8️⃣ MAIN
# ===============================
if __name__ == "__main__":
    app.run(debug=True)
