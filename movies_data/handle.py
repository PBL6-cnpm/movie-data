import json, random
from collections import defaultdict, Counter

# === BƯỚC 1: Đọc dữ liệu gốc ===
with open("movies.json", "r", encoding="utf-8") as f:
    movies = json.load(f)

with open("actor.json", "r", encoding="utf-8") as f:
    all_actors = json.load(f)

# === BƯỚC 2: Tạo map lưu photo_file từ movies.json gốc ===
actor_photo_map = {}
for movie in movies:
    for a in movie.get("actors", []):
        if a["name"] not in actor_photo_map and a.get("photo_file"):
            actor_photo_map[a["name"]] = a["photo_file"]

# === BƯỚC 3: Chọn ngẫu nhiên 100 diễn viên từ actor.json ===
random.shuffle(all_actors)
selected_actors = all_actors[:100]
selected_actor_map = {a["name"]: a for a in selected_actors}
selected_names = list(selected_actor_map.keys())

print(f"✅ Đã chọn {len(selected_actors)} diễn viên.")

# === BƯỚC 4: Hàm lấy ảnh diễn viên (ưu tiên từ movie gốc) ===
def get_actor_photo(name):
    return (
        actor_photo_map.get(name)
        or selected_actor_map.get(name, {}).get("photo_file")
        or selected_actor_map.get(name, {}).get("photo")
        or selected_actor_map.get(name, {}).get("image")
        or ""
    )

# === BƯỚC 5: Xây dựng danh sách diễn viên với số phim ngẫu nhiên (3–6) ===
actor_to_movies = defaultdict(list)
actor_target_count = {a["name"]: random.randint(3, 6) for a in selected_actors}

# === BƯỚC 6: Gán ngẫu nhiên diễn viên cho phim ===
for movie in movies:
    chosen_actors = random.sample(selected_actors, k=random.randint(3, 5))
    movie["actors"] = []
    for a in chosen_actors:
        if len(actor_to_movies[a["name"]]) < actor_target_count[a["name"]]:
            movie["actors"].append({
                "name": a["name"],
                "photo_file": get_actor_photo(a["name"])
            })
            actor_to_movies[a["name"]].append(movie["id"])

# === BƯỚC 7: Bổ sung diễn viên chưa đủ số phim mục tiêu ===
for actor_name, acted_in in actor_to_movies.items():
    while len(acted_in) < actor_target_count[actor_name]:
        movie = random.choice(movies)
        existing_names = [a["name"] for a in movie["actors"]]
        if actor_name not in existing_names:
            movie["actors"].append({
                "name": actor_name,
                "photo_file": get_actor_photo(actor_name)
            })
            actor_to_movies[actor_name].append(movie["id"])

# === BƯỚC 8: Xuất file kết quả ===
with open("balanced_movies.json", "w", encoding="utf-8") as f:
    json.dump(movies, f, ensure_ascii=False, indent=2)

with open("balanced_actor.json", "w", encoding="utf-8") as f:
    json.dump(selected_actors, f, ensure_ascii=False, indent=2)

# === BƯỚC 9: Thống kê kết quả ===
actor_count = Counter({k: len(v) for k, v in actor_to_movies.items()})
min_appear = min(actor_count.values())
max_appear = max(actor_count.values())
avg_appear = sum(actor_count.values()) / len(actor_count)

print("🎬 Kết quả thống kê:")
print(f"   • Trung bình mỗi diễn viên đóng {avg_appear:.2f} phim")
print(f"   • Ít nhất: {min_appear}, Nhiều nhất: {max_appear}")
print("🎉 Đã tạo file balanced_movies.json, balanced_actor.json")
