import json
import random
from collections import Counter

# Load the files
with open('actor.json', 'r', encoding='utf-8') as f:
    actor_list = json.load(f)

with open('movies.json', 'r', encoding='utf-8') as f:
    movies_list = json.load(f)

# Build photo map from original movies (reuse photos for actors where available)
photo_map = {}
for movie in movies_list:
    for act in movie['actors']:
        if act['name'] not in photo_map:  # Keep first photo found
            photo_map[act['name']] = act['photo_file']

# Parameters
TARGET_ACTORS = 100
MIN_ACTORS_PER_MOVIE = 3
MAX_ACTORS_PER_MOVIE = 5
NUM_MOVIES = len(movies_list)  # ~120
TARGET_MOVIES_PER_ACTOR = 4  # Aim for 4-5; adjust if needed

# Select 100 random actors from actor.json
all_actor_names = [actor['name'] for actor in actor_list]
random.shuffle(all_actor_names)  # For randomness
selected_names = all_actor_names[:TARGET_ACTORS]
selected_actors = [actor for actor in actor_list if actor['name'] in set(selected_names)]

# To balance: Assign actors to movies such that each actor appears ~4-5 times
# First, calculate total slots needed: avg 4 per movie
total_slots = NUM_MOVIES * 4
slots_per_actor = total_slots // TARGET_ACTORS
extra_slots = total_slots % TARGET_ACTORS

# Create assignment list: each actor repeated their slots
assignments = []
for i, name in enumerate(selected_names):
    repeats = slots_per_actor + (1 if i < extra_slots else 0)
    assignments.extend([name] * repeats)

# Shuffle assignments for randomness
random.shuffle(assignments)

# Now, assign to movies: each movie gets 3-5 random from assignments, but track usage to balance
actor_usage = Counter()
movie_assignments = []
idx = 0
for _ in range(NUM_MOVIES):
    num_actors = random.randint(MIN_ACTORS_PER_MOVIE, MAX_ACTORS_PER_MOVIE)
    movie_actors = []
    for _ in range(num_actors):
        # Find next unused or low-usage actor
        while idx < len(assignments) and assignments[idx] in movie_actors:  # Avoid duplicate in same movie
            idx += 1
        if idx >= len(assignments):
            # Wrap around or reuse low usage
            low_usage = min(actor_usage, key=actor_usage.get)
            name = low_usage
        else:
            name = assignments[idx]
            idx += 1
        movie_actors.append(name)
        actor_usage[name] += 1
    movie_assignments.append(movie_actors)

# Update movies with new actors
for i, movie in enumerate(movies_list):
    movie['actors'] = [
        {
            'name': name,
            'photo_file': photo_map.get(name, '')  # Reuse original photo if available, else empty
        }
        for name in movie_assignments[i]
    ]

# Verify balance
min_count = min(actor_usage.values())
max_count = max(actor_usage.values())
avg_count = sum(actor_usage.values()) / len(actor_usage)
print(f"Balance check: {TARGET_ACTORS} actors, min movies={min_count}, max={max_count}, avg={avg_count:.1f}")

# Prepare new files
new_actor_list = selected_actors
new_actor_from_movies = sorted(selected_names)

# Write new files
with open('new_actor.json', 'w', encoding='utf-8') as f:
    json.dump(new_actor_list, f, indent=4, ensure_ascii=False)

with open('new_actor_from_movies.json', 'w', encoding='utf-8') as f:
    json.dump(new_actor_from_movies, f, indent=4, ensure_ascii=False)

with open('new_movies.json', 'w', encoding='utf-8') as f:
    json.dump(movies_list, f, indent=4, ensure_ascii=False)

print(f"Created new files with {TARGET_ACTORS} actors from actor.json.")
print(f"Each movie has {MIN_ACTORS_PER_MOVIE}-{MAX_ACTORS_PER_MOVIE} actors.")
print(f"Each actor appears in {min_count}-{max_count} movies (avg {avg_count:.1f}).")