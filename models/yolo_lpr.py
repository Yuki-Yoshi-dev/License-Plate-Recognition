import cv2
import easyocr
import os
from ultralytics import YOLO

# --- CẤU HÌNH BẮT BUỘC ---
try:
    # Đảm bảo file 'mohinhnhandienbienso.pt' nằm cùng thư mục
    model = YOLO('mohinhnhandienbienso.pt')
except Exception as e:
    print(f"Lỗi khi tải mô hình: {e}")
    print("Vui lòng đảm bảo file 'mohinhnhandienbienso.pt' nằm trong cùng thư mục với script này.")
    exit()

# 1. KHỞI TẠO EASYOCR: Chỉ dùng Tiếng Anh (Tốt hơn cho phân biệt chữ/số Latin)
reader = easyocr.Reader(['en'])

def recognize_license_plate_with_yolo(image_path):
    """
    Phát hiện biển số, gộp kết quả, và sử dụng allowlist/CLAHE để khắc phục lỗi '3'/'B'.
    """
    image = cv2.imread(image_path)
    if image is None:
        print(f"Lỗi: Không thể đọc ảnh từ đường dẫn {image_path}")
        return

    # Dự đoán bằng mô hình YOLOv8: conf=0.5, không iou.
    results = model(image, conf=0.5, verbose=False)

    print(f"\n--- Đang xử lý ảnh: {os.path.basename(image_path)} ---")
    
    found_plate = False
    
    # 2. ALLOWLIST: Chỉ cho phép số và chữ cái
    allowlist_chars = '0123456789ABCDEFGHKLMNPSTUVXYZ'
    
    for result in results:
        boxes = result.boxes.xyxy.tolist()
        
        for box in boxes:
            x1, y1, x2, y2 = [int(i) for i in box]
            
            cropped_plate = image[int(y1):int(y2), int(x1):int(x2)]

            if cropped_plate.size == 0:
                continue

            # --- TIỀN XỬ LÝ ẢNH & GỌI EASYOCR ---
            try:
                gray_plate = cv2.cvtColor(cropped_plate, cv2.COLOR_BGR2GRAY)
                clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
                enhanced_plate = clahe.apply(gray_plate)
                
                # GỌI EASYOCR: Bỏ low_text=0.4, chỉ dùng allowlist nghiêm ngặt
                ocr_results = reader.readtext(
                    enhanced_plate,
                    allowlist=allowlist_chars
                )
            except cv2.error:
                # Nếu lỗi, sử dụng ảnh gốc
                ocr_results = reader.readtext(
                    cropped_plate,
                    allowlist=allowlist_chars
                )
            
            # --- LOGIC GỘP VÀ HIỂN THỊ KẾT QUẢ ---
            combined_text_parts = []
            
            if ocr_results:
                for (bbox, text, prob) in ocr_results:
                    cleaned_text = "".join(char for char in text if char.isalnum()).upper()
                    if len(cleaned_text) > 0:
                        combined_text_parts.append(cleaned_text)

                if combined_text_parts:
                    final_plate_text = "".join(combined_text_parts)
                    
                    if len(final_plate_text) > 0:
                        found_plate = True
                        print(f"✅ Tìm thấy biển số đã gộp: {final_plate_text}")
                        
                        cv2.rectangle(image, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 2)
                        cv2.putText(
                            image,
                            final_plate_text,
                            (int(x1), int(y1) - 10),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.7,
                            (255, 0, 0),
                            2
                        )

    if not found_plate:
        print("❌ Không tìm thấy biển số xe hoặc biển số không rõ ràng.")

    # --- THAY ĐỔI: CỐ ĐỊNH KÍCH THƯỚC CỬA SỔ HIỂN THỊ ---
    display_width = 800
    display_height = 600
    
    if image is not None and image.shape[0] > 0 and image.shape[1] > 0:
        resized_image = cv2.resize(image, (display_width, display_height))
        cv2.imshow("Kết quả nhận diện (800x600)", resized_image)
    else:
        print("Lỗi: Không thể hiển thị ảnh.")
        
    cv2.waitKey(0)
    cv2.destroyAllWindows()

if __name__ == "__main__":
    image_folder = "../images"
    if not os.path.exists(image_folder):
        print(f"Lỗi: Không tìm thấy thư mục ảnh thử nghiệm '{image_folder}'.")
    else:
        for filename in os.listdir(image_folder):
            image_path = os.path.join(image_folder, filename)
            if filename.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp', '.gif')):
                recognize_license_plate_with_yolo(image_path)
