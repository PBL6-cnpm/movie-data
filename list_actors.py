import json

# Đọc file movie.json
with open("movies_data/movies.json", "r", encoding="utf-8") as f:
    movies_data = json.load(f)

# Tập hợp để loại bỏ trùng lặp
actor_names = set()

# Duyệt qua từng movie
for movie in movies_data:
    for actor in movie.get("actors", []):
        name = actor.get("name")
        if name:
            actor_names.add(name)

# Chuyển set về list và sắp xếp theo alphabet
unique_actors = sorted(actor_names)

# Ghi ra file actors_from_movies.json
with open("movies_data/actors_from_movies.json", "w", encoding="utf-8") as f:
    json.dump(unique_actors, f, ensure_ascii=False, indent=2)

print(f"✅ Đã lấy {len(unique_actors)} diễn viên (không trùng lặp) từ movie.json")
