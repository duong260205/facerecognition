import face_recognition
import cv2
import pickle
import numpy as np
import os
import serial
import time

# --- CẤU HÌNH ---
encoding_file = "trainer.pickle" 
camera_source = 0                
SERIAL_PORT = 'COM6'             
BAUD_RATE = 9600                 

# --- BỘ LỌC KHẮT KHE (QUAN TRỌNG) ---
# Khoảng cách tối đa để chấp nhận là người quen (Thử mức 0.35 đến 0.38)
STRICT_TOLERANCE = 0.38 

# --- KHỞI TẠO SERIAL ---
ser = None
try:
    ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=0.1)
    print(f"[KẾT NỐI] Đã nhận diện STM32 tại {SERIAL_PORT}")
    time.sleep(2) 
except Exception as e:
    print(f"[CẢNH BÁO] Không thấy STM32 ({e}). Chạy chế độ chỉ Camera.")

if not os.path.exists(encoding_file):
    print(f"[LỖI] Không tìm thấy file '{encoding_file}'. Bạn đã train chưa?")
    exit()

data = pickle.loads(open(encoding_file, "rb").read())
cap = cv2.VideoCapture(camera_source)

last_send_time = 0
send_interval = 0.2  

print("[SẴN SÀNG] Đang chạy Camera...")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
    rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

    face_locations = face_recognition.face_locations(rgb_small_frame)
    face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)

    name_to_send = "NoFace,0" 
    display_names = [] 

    for face_encoding in face_encodings:
        face_distances = face_recognition.face_distance(data["encodings"], face_encoding)
        best_match_index = np.argmin(face_distances)
        dist = face_distances[best_match_index]
        
        # Công thức tính % đơn giản: Khoảng cách càng nhỏ, % càng cao
        # VD: dist = 0.35 -> % = (1 - 0.35)*100 = 65.0%
        conf_percent = round((1.0 - dist) * 100, 1)

        # SIẾT CHẶT: Chỉ công nhận nếu khoảng cách <= STRICT_TOLERANCE
        if dist <= STRICT_TOLERANCE:
            name = data["names"][best_match_index]
        else:
            name = "Unknown"
            # Nếu là người lạ, ép % về 0 để gửi xuống STM32 (Tùy chọn)
            conf_percent = 0 
        
        display_text = f"{name}" if name != "Unknown" else "Unknown"
        display_names.append(display_text)
        
        if name != "Unknown" and name_to_send in ["NoFace,0", "Unknown,0"]:
            name_to_send = f"{name},{conf_percent}"
    
    if len(face_encodings) > 0 and name_to_send == "NoFace,0":
        name_to_send = "Unknown,0"

    # --- PHẦN GỬI TÍN HIỆU XUỐNG STM32 ---
    if ser is not None and (time.time() - last_send_time > send_interval):
        final_message = name_to_send + '\n' 
        try:
            ser.write(final_message.encode('utf-8'))
            print(f"--> Gửi xuống STM32: {final_message.strip()}")
        except:
            pass 
        last_send_time = time.time()

    # --- VẼ KHUNG HÌNH ---
    for (top, right, bottom, left), display_text in zip(face_locations, display_names):
        top *= 4
        right *= 4
        bottom *= 4
        left *= 4

        color = (0, 0, 255) if display_text == "Unknown" else (0, 255, 0)
        cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
        cv2.rectangle(frame, (left, bottom - 35), (right, bottom), color, cv2.FILLED)
        cv2.putText(frame, display_text, (left + 6, bottom - 6), cv2.FONT_HERSHEY_DUPLEX, 0.7, (255, 255, 255), 1)

    cv2.imshow('He thong Nhan dien Khuon mat', frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

if ser is not None:
    ser.close()
cap.release()
cv2.destroyAllWindows()