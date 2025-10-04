# import uuid
# import mysql.connector
# import json

# # Kết nối MySQL
# conn = mysql.connector.connect(
#     host="34.143.142.38",
#     port=3307,
#     user="pbl6",
#     password="pbl6",
#     database="pbl6"
# )
# cursor = conn.cursor()

# # Đọc JSON
# with open("movies_data/movies.json", "r", encoding="utf-8") as f:
#     data = json.load(f)

# for movie in data:
#     movie_id = str(uuid.uuid4())

#     # =======================
#     # 1. Insert movie
#     # =======================
#     cursor.execute("""
#         INSERT INTO movie (
#             movie_id, name, description, duration, age_limit, director,
#             trailer, poster, release_date, created_at, updated_at
#         )
#         VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,NOW(),NOW())
#     """, (
#         movie_id,
#         movie.get("name"),
#         movie.get("description"),
#         movie.get("duration"),
#         movie.get("age_limit"),
#         ", ".join(movie.get("directors", [])),  # nhiều director -> join chuỗi
#         movie.get("trailer_url"),
#         movie.get("poster_file"),
#         movie.get("release_date"),
#     ))

#     # =======================
#     # 2. Xử lý genres + movie_genre
#     # =======================
#     for genre_name in movie.get("genres", []):
#         cursor.execute("SELECT genre_id FROM genre WHERE name = %s", (genre_name,))
#         result = cursor.fetchone()

#         if result:
#             genre_id = result[0]
#         else:
#             genre_id = str(uuid.uuid4())
#             cursor.execute("""
#                 INSERT INTO genre (genre_id, name, created_at, updated_at)
#                 VALUES (%s, %s, NOW(), NOW())
#             """, (genre_id, genre_name))

#         # Liên kết movie với genre
#         cursor.execute("""
#             INSERT INTO movie_genre (movie_id, genre_id, created_at, updated_at)
#             VALUES (%s, %s, NOW(), NOW())
#         """, (movie_id, genre_id))

#     # =======================
#     # 3. Xử lý actors + movie_actor
#     # =======================
#     for actor in movie.get("actors", []):
#         actor_name = actor.get("name")
#         actor_photo = actor.get("photo_file")

#         cursor.execute("SELECT actor_id FROM actor WHERE name = %s", (actor_name,))
#         result = cursor.fetchone()

#         if result:
#             actor_id = result[0]
#         else:
#             actor_id = str(uuid.uuid4())
#             cursor.execute("""
#                 INSERT INTO actor (actor_id, name, description, picture, created_at, updated_at)
#                 VALUES (%s, %s, %s, %s, NOW(), NOW())
#             """, (actor_id, actor_name, "abc", actor_photo))

#         # Liên kết movie với actor
#         cursor.execute("""
#             INSERT INTO movie_actor (movie_id, actor_id, created_at, updated_at)
#             VALUES (%s, %s, NOW(), NOW())
#         """, (movie_id, actor_id))

# # Commit thay đổi
# conn.commit()
# cursor.close()
# conn.close()

# print("✅ Đã import dữ liệu JSON vào MySQL thành công!")


import uuid
import mysql.connector
import json

# Kết nối MySQL
conn = mysql.connector.connect(
    host="34.143.142.38",
    # host="localhost",
    port=3307,
    user="pbl6",
    password="pbl6",
    database="pbl6"
)
cursor = conn.cursor()

# Đọc movies.json
with open("movies_data/movies.json", "r", encoding="utf-8") as f:
    movies_data = json.load(f)

# Đọc actors.json
with open("movies_data/actor.json", "r", encoding="utf-8") as f:
    actors_data = json.load(f)

# Tạo dictionary map actor_name -> description
actor_descriptions = {a["name"]: a.get("description", "") for a in actors_data}

for movie in movies_data:
    movie_id = str(uuid.uuid4())

    # =======================
    # 1. Insert movie
    # =======================
    cursor.execute("""
        INSERT INTO movie (
            movie_id, name, description, duration, age_limit, director,
            trailer, poster, release_date, created_at, updated_at
        )
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,NOW(),NOW())
    """, (
        movie_id,
        movie.get("name"),
        movie.get("description"),
        movie.get("duration"),
        movie.get("age_limit"),
        ", ".join(movie.get("directors", [])),  # nhiều director -> join chuỗi
        movie.get("trailer_url"),
        movie.get("poster_file"),
        movie.get("release_date"),
    ))

    # =======================
    # 2. Genres + movie_genre
    # =======================
    for genre_name in movie.get("genres", []):
        cursor.execute("SELECT genre_id FROM genre WHERE name = %s", (genre_name,))
        result = cursor.fetchone()

        if result:
            genre_id = result[0]
        else:
            genre_id = str(uuid.uuid4())
            cursor.execute("""
                INSERT INTO genre (genre_id, name, created_at, updated_at)
                VALUES (%s, %s, NOW(), NOW())
            """, (genre_id, genre_name))

        cursor.execute("""
            INSERT INTO movie_genre (movie_id, genre_id, created_at, updated_at)
            VALUES (%s, %s, NOW(), NOW())
        """, (movie_id, genre_id))

    # =======================
    # 3. Actors + movie_actor
    # =======================
    for actor in movie.get("actors", []):
        actor_name = actor.get("name")
        actor_photo = actor.get("photo_file")
        actor_desc = actor_descriptions.get(actor_name, "")  # lấy từ actor.json

        cursor.execute("SELECT actor_id FROM actor WHERE name = %s", (actor_name,))
        result = cursor.fetchone()

        if result:
            actor_id = result[0]
        else:
            actor_id = str(uuid.uuid4())
            cursor.execute("""
                INSERT INTO actor (actor_id, name, description, picture, created_at, updated_at)
                VALUES (%s, %s, %s, %s, NOW(), NOW())
            """, (actor_id, actor_name, actor_desc, actor_photo))

        cursor.execute("""
            INSERT INTO movie_actor (movie_id, actor_id, created_at, updated_at)
            VALUES (%s, %s, NOW(), NOW())
        """, (movie_id, actor_id))

# Commit thay đổi
conn.commit()
cursor.close()
conn.close()

print("✅ Đã import dữ liệu JSON vào MySQL thành công!")

