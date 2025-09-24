import cloudinary
import cloudinary.uploader
import cloudinary.api
import json
import os

# Cấu hình Cloudinary
cloudinary.config(
    cloud_name='',
    api_key='',
    api_secret=''
)

base_dir = os.path.dirname(os.path.abspath(__file__))
json_path = os.path.join(base_dir, 'movies.json')
actor_photos_dir = os.path.join(base_dir, 'actor_photos')
posters_dir = os.path.join(base_dir, 'posters')

def delete_all_images(folder):
    print(f"Đang xóa ảnh trong Cloudinary folder: {folder}")
    next_cursor = None
    while True:
        if next_cursor:
            resources = cloudinary.api.resources(type='upload', prefix=folder, max_results=500, next_cursor=next_cursor)
        else:
            resources = cloudinary.api.resources(type='upload', prefix=folder, max_results=500)
        for item in resources.get('resources', []):
            public_id = item['public_id']
            cloudinary.uploader.destroy(public_id)
        next_cursor = resources.get('next_cursor')
        if not next_cursor:
            break

def upload_images(local_folder, cloud_folder):
    print(f"Đang upload ảnh từ {local_folder} lên Cloudinary folder: {cloud_folder}")
    mapping = {}
    for filename in os.listdir(local_folder):
        if filename.lower().endswith(('.jpg', '.jpeg', '.png')):
            file_path = os.path.join(local_folder, filename)
            result = cloudinary.uploader.upload(file_path, folder=cloud_folder)
            mapping[filename] = result['secure_url']
    return mapping

def main():
    # Xóa toàn bộ ảnh cũ trên Cloudinary
    delete_all_images('actor_photos')
    delete_all_images('posters')

    # Upload lại ảnh từ thư mục gốc
    actor_links = upload_images(actor_photos_dir, 'actor_photos')
    poster_links = upload_images(posters_dir, 'posters')

    # Đọc movies.json
    with open(json_path, 'r', encoding='utf-8') as f:
        movies = json.load(f)

    # Cập nhật link poster và actor photo
    for movie in movies:
        poster_file = movie.get('poster_file')
        if poster_file:
            poster_name = os.path.basename(poster_file).replace("\\", "/").split("/")[-1]
            if poster_name in poster_links:
                movie['poster_file'] = poster_links[poster_name]

        if 'actors' in movie and isinstance(movie['actors'], list):
            for actor in movie['actors']:
                if 'photo_file' in actor:
                    actor_photo_name = os.path.basename(actor['photo_file']).replace("\\", "/").split("/")[-1]
                    if actor_photo_name in actor_links:
                        actor['photo_file'] = actor_links[actor_photo_name]

    # Ghi lại movies.json
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(movies, f, ensure_ascii=False, indent=2)

    print("Đã cập nhật link Cloudinary mới vào movies.json.")

if __name__ == "__main__":
    main()