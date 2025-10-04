import uuid
import mysql.connector
import json
import random
from datetime import datetime, timedelta
import os

# ========================
# 1. Kết nối MySQL (GIỮ NGUYÊN)
# ========================
conn = mysql.connector.connect(
    host="",
    port=0,
    user="",
    password="",
    database=""
)
cursor = conn.cursor(buffered=True)

# ========================
# 2. Tạo bảng nếu chưa tồn tại
# ========================
cursor.execute("""
CREATE TABLE IF NOT EXISTS genre (
    genre_id CHAR(36) PRIMARY KEY,
    name VARCHAR(255) UNIQUE,
    created_at DATETIME,
    updated_at DATETIME
);
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS actor (
    actor_id CHAR(36) PRIMARY KEY,
    name VARCHAR(255) UNIQUE,
    description TEXT,
    picture VARCHAR(255),
    created_at DATETIME,
    updated_at DATETIME
);
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS movie (
    movie_id CHAR(36) PRIMARY KEY,
    name VARCHAR(255) UNIQUE,
    description TEXT,
    duration INT,
    age_limit VARCHAR(50),
    director VARCHAR(255),
    trailer VARCHAR(255),
    poster VARCHAR(255),
    release_date DATE,
    screening_start DATE,
    screening_end DATE,
    created_at DATETIME,
    updated_at DATETIME
);
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS movie_genre (
    movie_id CHAR(36),
    genre_id CHAR(36),
    created_at DATETIME,
    updated_at DATETIME,
    PRIMARY KEY (movie_id, genre_id),
    FOREIGN KEY (movie_id) REFERENCES movie(movie_id) ON DELETE CASCADE,
    FOREIGN KEY (genre_id) REFERENCES genre(genre_id) ON DELETE CASCADE
);
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS movie_actor (
    movie_id CHAR(36),
    actor_id CHAR(36),
    created_at DATETIME,
    updated_at DATETIME,
    PRIMARY KEY (movie_id, actor_id),
    FOREIGN KEY (movie_id) REFERENCES movie(movie_id) ON DELETE CASCADE,
    FOREIGN KEY (actor_id) REFERENCES actor(actor_id) ON DELETE CASCADE
);
""")

conn.commit()

# ========================
# 3. Đọc dữ liệu JSON
# ========================
base_dir = os.path.dirname(os.path.abspath(__file__))

movies_path = os.path.join(base_dir, "movies_data", "balanced_movies.json")
actors_path = os.path.join(base_dir, "movies_data", "balanced_actor.json")

if not os.path.exists(movies_path):
    raise FileNotFoundError(f"❌ Không tìm thấy file: {movies_path}")
if not os.path.exists(actors_path):
    raise FileNotFoundError(f"❌ Không tìm thấy file: {actors_path}")

with open(movies_path, "r", encoding="utf-8") as f:
    movies_data = json.load(f)

with open(actors_path, "r", encoding="utf-8") as f:
    actors_data = json.load(f)

actor_descriptions = {a["name"]: a.get("description", "") for a in actors_data}

# ========================
# 4. Random ngày chiếu
# ========================
def random_screening_dates():
    start_range = datetime(2025, 10, 4)
    end_range = datetime(2026, 1, 9)

    delta = end_range - start_range
    random_days = random.randint(0, delta.days)
    screening_start = start_range + timedelta(days=random_days)

    duration_days = random.randint(25, 35)
    screening_end = screening_start + timedelta(days=duration_days)

    if screening_end > end_range:
        screening_end = end_range

    return screening_start.date(), screening_end.date()

# ========================
# 5. Import dữ liệu
# ========================
try:
    for movie in movies_data:
        movie_name = movie.get("name")
        movie_id = str(uuid.uuid4())

        screening_start, screening_end = random_screening_dates()
        print(f"🎬 Importing: {movie_name} ({screening_start} → {screening_end})")

        # Kiểm tra phim đã tồn tại
        cursor.execute("SELECT movie_id FROM movie WHERE name = %s", (movie_name,))
        result = cursor.fetchone()
        cursor.fetchall()  # 👉 tránh lỗi Unread result

        if result:
            existing_id = result[0]
            cursor.execute("""
                UPDATE movie SET
                    description=%s, duration=%s, age_limit=%s,
                    director=%s, trailer=%s, poster=%s,
                    release_date=%s, screening_start=%s, screening_end=%s,
                    updated_at=NOW()
                WHERE movie_id=%s
            """, (
                movie.get("description"),
                movie.get("duration"),
                movie.get("age_limit"),
                ", ".join(movie.get("directors", [])),
                movie.get("trailer_url"),
                movie.get("poster_file"),
                movie.get("release_date"),
                screening_start,
                screening_end,
                existing_id
            ))
            movie_id = existing_id
        else:
            cursor.execute("""
                INSERT INTO movie (
                    movie_id, name, description, duration, age_limit, director,
                    trailer, poster, release_date,
                    screening_start, screening_end, created_at, updated_at
                )
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,NOW(),NOW())
            """, (
                movie_id,
                movie_name,
                movie.get("description"),
                movie.get("duration"),
                movie.get("age_limit"),
                ", ".join(movie.get("directors", [])),
                movie.get("trailer_url"),
                movie.get("poster_file"),
                movie.get("release_date"),
                screening_start,
                screening_end
            ))

        # ===== Genres =====
        for genre_name in movie.get("genres", []):
            cursor.execute("SELECT genre_id FROM genre WHERE name = %s", (genre_name,))
            result = cursor.fetchone()
            cursor.fetchall()
            if result:
                genre_id = result[0]
            else:
                genre_id = str(uuid.uuid4())
                cursor.execute("""
                    INSERT INTO genre (genre_id, name, created_at, updated_at)
                    VALUES (%s, %s, NOW(), NOW())
                """, (genre_id, genre_name))

            cursor.execute("""
                REPLACE INTO movie_genre (movie_id, genre_id, created_at, updated_at)
                VALUES (%s, %s, NOW(), NOW())
            """, (movie_id, genre_id))

        # ===== Actors =====
        for actor in movie.get("actors", []):
            actor_name = actor.get("name")
            actor_photo = actor.get("photo_file")
            actor_desc = actor_descriptions.get(actor_name, "")

            cursor.execute("SELECT actor_id FROM actor WHERE name = %s", (actor_name,))
            result = cursor.fetchone()
            cursor.fetchall()
            if result:
                actor_id = result[0]
                cursor.execute("""
                    UPDATE actor SET
                        description=%s, picture=%s, updated_at=NOW()
                    WHERE actor_id=%s
                """, (actor_desc, actor_photo, actor_id))
            else:
                actor_id = str(uuid.uuid4())
                cursor.execute("""
                    INSERT INTO actor (actor_id, name, description, picture, created_at, updated_at)
                    VALUES (%s, %s, %s, %s, NOW(), NOW())
                """, (actor_id, actor_name, actor_desc, actor_photo))

            cursor.execute("""
                REPLACE INTO movie_actor (movie_id, actor_id, created_at, updated_at)
                VALUES (%s, %s, NOW(), NOW())
            """, (movie_id, actor_id))

        conn.commit()  # ✅ commit mỗi phim để tránh rollback toàn bộ nếu lỗi

    print("\n✅ Đã import + cập nhật dữ liệu thành công!")

except Exception as e:
    conn.rollback()
    print(f"\n❌ Lỗi khi import: {e}")

finally:
    cursor.close()
    conn.close()
