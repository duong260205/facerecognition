# import face_recognition
# import os
# import pickle
# import cv2

# dataset_path = "dataset"
# encoding_file = "trainer.pickle"

# # Danh sách chứa encoding và tên
# known_encodings = []
# known_names = []

# print("--> Bắt đầu quá trình training (encode)... Vui lòng đợi.")

# # Duyệt qua các thư mục trong dataset
# for name in os.listdir(dataset_path):
#     person_dir = os.path.join(dataset_path, name)

#     if not os.path.isdir(person_dir):
#         continue

#     print(f"--- Đang xử lý: {name}")

#     # Duyệt qua từng ảnh của người đó
#     for filename in os.listdir(person_dir):
#         if filename.endswith(('.jpg', '.jpeg', '.png')):
#             image_path = os.path.join(person_dir, filename)

#             # Đọc ảnh và chuyển sang RGB
#             image = cv2.imread(image_path)
#             rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

#             # Phát hiện vị trí khuôn mặt
#             boxes = face_recognition.face_locations(rgb_image, model="hog")

#             # Mã hóa khuôn mặt
#             encodings = face_recognition.face_encodings(rgb_image, boxes)

#             # Lưu encoding vào danh sách
#             for encoding in encodings:
#                 known_encodings.append(encoding)
#                 known_names.append(name)

# print("\n--> Đang lưu dữ liệu ra file...")
# data = {"encodings": known_encodings, "names": known_names}

# with open(encoding_file, "wb") as f:
#     f.write(pickle.dumps(data))

# print("--> Hoàn tất! Đã tạo file 'trainer.pickle'. Bạn có thể chạy bước 3.")
import face_recognition
import os
import pickle
import cv2

dataset_path = "dataset"
encoding_file = "trainer.pickle"

known_encodings = []
known_names = []

print("--> BẮT ĐẦU QUÁ TRÌNH TRAINING... Vui lòng đợi.")

# Duyệt qua các thư mục trong dataset
for name in os.listdir(dataset_path):
    person_dir = os.path.join(dataset_path, name)

    if not os.path.isdir(person_dir):
        continue

    print(f"\n--- Đang xử lý bộ dữ liệu của: {name} ---")
    
    # Lấy danh sách ảnh để đếm tổng số lượng
    image_files = [f for f in os.listdir(person_dir) if f.endswith(('.jpg', '.jpeg', '.png'))]
    total_images = len(image_files)

    # Duyệt qua từng ảnh của người đó
    for idx, filename in enumerate(image_files):
        image_path = os.path.join(person_dir, filename)

        # In tiến trình (end="" giúp in trên cùng 1 dòng)
        print(f"  + Đang đọc ảnh {idx + 1}/{total_images} ({filename})...", end=" ")

        # Đọc ảnh và chuyển sang RGB
        image = cv2.imread(image_path)
        if image is None:
            print("[LỖI] Không thể đọc file ảnh.")
            continue

        rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

        # Phát hiện vị trí khuôn mặt
        # Lưu ý: "hog" chạy nhanh trên CPU. Nếu máy bạn có Card đồ hoạ (GPU) xịn, có thể đổi thành "cnn" để siêu chính xác.
        boxes = face_recognition.face_locations(rgb_image, model="hog")

        # Kiểm tra xem có tìm thấy khuôn mặt nào trong ảnh không
        if len(boxes) == 0:
            print("[BỎ QUA] Không tìm thấy khuôn mặt rõ ràng.")
            continue

        # Mã hóa khuôn mặt
        encodings = face_recognition.face_encodings(rgb_image, boxes)

        # Lưu encoding vào danh sách
        for encoding in encodings:
            known_encodings.append(encoding)
            known_names.append(name)
        
        print("[OK]") # Báo hiệu ảnh này đã trích xuất dữ liệu thành công

print("\n--> Đang đóng gói dữ liệu...")
data = {"encodings": known_encodings, "names": known_names}

with open(encoding_file, "wb") as f:
    f.write(pickle.dumps(data))

print("=========================================")
print(f"--> HOÀN TẤT! Đã tạo file '{encoding_file}'.")
print(f"--> Tổng số khuôn mặt đã học thành công: {len(known_encodings)}")
print("--> Bây giờ bạn có thể chạy file Nhận diện chính!")
print("=========================================")