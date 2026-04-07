# import cv2
# import os
# import time

# # Tạo thư mục chứa dữ liệu nếu chưa có
# dataset_path = "dataset"
# if not os.path.exists(dataset_path):
#     os.makedirs(dataset_path)

# # Nhập tên người cần chụp (Không dấu, viết liền)
# name = input("Nhập tên của bạn (viết liền không dấu, vd: Duong): ")
# save_path = os.path.join(dataset_path, name)

# # Tạo thư mục riêng cho người đó
# if not os.path.exists(save_path):
#     os.makedirs(save_path)

# cap = cv2.VideoCapture(0)
# print("--> Nhấn 'SPACE' (dấu cách) để chụp ảnh. Nhấn 'q' để thoát.")
# print("--> Hãy xoay nhẹ khuôn mặt các góc để dữ liệu tốt hơn.")

# img_count = 0

# while True:
#     ret, frame = cap.read()
#     if not ret:
#         break

#     # Hiển thị số lượng ảnh đã chụp
#     cv2.putText(frame, f"Anh da chup: {img_count}", (10, 50), cv2.FONT_HERSHEY_PLAIN, 2, (0, 255, 0), 2)
#     cv2.imshow("Buoc 1: Chup Anh", frame)

#     key = cv2.waitKey(1)

#     # Nhấn 'q' để thoát
#     if key & 0xFF == ord('q'):
#         break

#     # Nhấn SPACE để chụp và lưu ảnh
#     if key & 0xFF == 32:  # 32 là mã ASCII của phím Space
#         img_name = f"{name}_{img_count}.jpg"
#         img_path = os.path.join(save_path, img_name)

#         # Lưu ảnh
#         cv2.imwrite(img_path, frame)
#         print(f"Đã lưu: {img_path}")
#         img_count += 1
#         time.sleep(0.2)  # Dừng một chút để tránh chụp trùng lặp quá nhanh

# cap.release()
# cv2.destroyAllWindows()
import cv2
import os
import time

# --- CẤU HÌNH ---
dataset_path = "dataset"
if not os.path.exists(dataset_path):
    os.makedirs(dataset_path)

name = input("Nhap ten cua ban (viet lien khong dau, vd: Duong): ")
save_path = os.path.join(dataset_path, name)

if not os.path.exists(save_path):
    os.makedirs(save_path)

# --- CÁC BƯỚC HƯỚNG DẪN QUAY ĐẦU ---
# Mỗi bước chụp 10 ảnh
phases = [
    {"msg": "1. NHIN THANG vao camera", "count": 10},
    {"msg": "2. Quay nhe mat sang TRAI", "count": 10},
    {"msg": "3. Quay nhe mat sang PHAI", "count": 10},
    {"msg": "4. Nguoc nhe mat len TREN", "count": 10},
    {"msg": "5. Cui nhe mat xuong DUOI", "count": 10}
]

cap = cv2.VideoCapture(0)

print("--> Chuan bi: Nhan phím 's' de BAT DAU qua trinh quet khuon mat.")
print("--> Nhan 'q' de thoat ngang.")

current_phase = 0
img_count_in_phase = 0
total_img_count = 0
is_scanning = False
last_capture_time = 0

# Thời gian chờ giữa các góc quay để người dùng kịp chỉnh tư thế
transition_time = 0
WAIT_TIME = 2.0 

while True:
    ret, frame = cap.read()
    if not ret:
        break

    # Lấy kích thước khung hình để vẽ UI
    h, w, _ = frame.shape
    center_x, center_y = w // 2, h // 2

    # Vẽ khung hình Oval (giống khuôn mặt) ở giữa màn hình làm form chuẩn
    cv2.ellipse(frame, (center_x, center_y), (100, 140), 0, 0, 360, (255, 255, 255), 2)

    if not is_scanning:
        # TRẠNG THÁI 1: CHỜ BẮT ĐẦU
        cv2.putText(frame, "Dua mat vao khung Oval", (center_x - 130, 50), cv2.FONT_HERSHEY_DUPLEX, 0.7, (0, 255, 255), 1)
        cv2.putText(frame, "Nhan 's' de BAT DAU", (center_x - 110, h - 30), cv2.FONT_HERSHEY_DUPLEX, 0.7, (0, 255, 0), 1)
    
    elif current_phase < len(phases):
        # TRẠNG THÁI 2: ĐANG QUÉT (CHẠY QUA TỪNG GÓC ĐỘ)
        phase_info = phases[current_phase]
        
        # Nếu đang trong thời gian chờ chuyển góc
        if time.time() < transition_time:
            cv2.putText(frame, phase_info["msg"], (30, 50), cv2.FONT_HERSHEY_DUPLEX, 0.8, (0, 255, 255), 2)
            cv2.putText(frame, "Chuan bi...", (center_x - 70, h - 30), cv2.FONT_HERSHEY_DUPLEX, 0.8, (0, 165, 255), 2)
            cv2.ellipse(frame, (center_x, center_y), (100, 140), 0, 0, 360, (0, 165, 255), 3) # Đổi màu Oval sang Cam
        else:
            # Bắt đầu chụp liên tục cho góc này
            cv2.putText(frame, phase_info["msg"], (30, 50), cv2.FONT_HERSHEY_DUPLEX, 0.8, (0, 255, 0), 2)
            cv2.ellipse(frame, (center_x, center_y), (100, 140), 0, 0, 360, (0, 255, 0), 3) # Đổi màu Oval sang Xanh lá
            
            # Chụp 1 bức mỗi 0.2 giây
            if time.time() - last_capture_time > 0.2:
                img_name = f"{name}_{current_phase}_{img_count_in_phase}.jpg"
                img_path = os.path.join(save_path, img_name)
                cv2.imwrite(img_path, frame)
                
                img_count_in_phase += 1
                total_img_count += 1
                last_capture_time = time.time()
                
                # Hiển thị hiệu ứng chớp nháy khi chụp
                cv2.rectangle(frame, (0, 0), (w, h), (255, 255, 255), 5)

            # Cập nhật thanh tiến trình (số ảnh đã chụp / tổng số ảnh của góc này)
            progress_text = f"Dang chup: {img_count_in_phase}/{phase_info['count']}"
            cv2.putText(frame, progress_text, (center_x - 100, h - 30), cv2.FONT_HERSHEY_DUPLEX, 0.7, (0, 255, 0), 1)

            # Chuyển sang góc tiếp theo khi chụp đủ
            if img_count_in_phase >= phase_info["count"]:
                current_phase += 1
                img_count_in_phase = 0
                transition_time = time.time() + WAIT_TIME # Set thời gian chờ 2s cho bước tiếp theo

    else:
        # TRẠNG THÁI 3: HOÀN THÀNH
        cv2.putText(frame, "HOAN THANH!", (center_x - 80, center_y), cv2.FONT_HERSHEY_DUPLEX, 1.0, (0, 255, 0), 2)
        cv2.putText(frame, f"Da luu {total_img_count} anh.", (center_x - 90, center_y + 40), cv2.FONT_HERSHEY_DUPLEX, 0.8, (255, 255, 255), 1)
        cv2.putText(frame, "Nhan 'q' de thoat.", (center_x - 90, h - 30), cv2.FONT_HERSHEY_DUPLEX, 0.7, (0, 0, 255), 1)

    # Hiển thị màn hình
    cv2.imshow("He thong Thu thap Du lieu Khuon mat", frame)

    key = cv2.waitKey(1)
    
    if key & 0xFF == ord('q'):
        break
    elif key & 0xFF == ord('s') and not is_scanning:
        is_scanning = True
        transition_time = time.time() + 1.0 # Đợi 1s rồi mới bắt đầu bước 1

cap.release()
cv2.destroyAllWindows()