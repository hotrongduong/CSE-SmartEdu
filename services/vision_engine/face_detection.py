import cv2
import numpy as np
import base64
import face_recognition

class FaceProctoring:
    def detect_violation(self, image_base64):
        """
        Hàm nhận diện gian lận qua khuôn mặt.
        Input: Chuỗi Base64 của ảnh (từ Webcam gửi về).
        Output: Chuỗi thông báo trạng thái ("AN TOÀN", "VẮNG MẶT", "NHIỀU NGƯỜI").
        """
        try:
            if ',' in image_base64:
                encoded_data = image_base64.split(',')[1]
            else:
                encoded_data = image_base64

            nparr = np.frombuffer(base64.b64decode(encoded_data), np.uint8)
            frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

            small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
            
            rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

            face_locations = face_recognition.face_locations(rgb_small_frame, model="hog")
            
            num_faces = len(face_locations)

            if num_faces == 0:
                return "VẮNG MẶT (Không thấy người)"
            elif num_faces > 1:
                return "GIAN LẬN (Phát hiện nhiều người)"
            
            return "AN TOÀN"

        except Exception as e:
            print(f"[AI ERROR]: {str(e)}")
            return "LỖI HỆ THỐNG"