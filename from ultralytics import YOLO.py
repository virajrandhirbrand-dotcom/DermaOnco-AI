from ultralytics import YOLO
import cv2
import os

# Load YOLOv8 model
model_path = "best.pt"  # Update this path to your model file
if not os.path.exists(model_path):
    raise FileNotFoundError(f"Model file not found at {model_path}")
model = YOLO(model_path)

# Run detection
image_path = "test_image.jpg"  # Update this path to your test image
if not os.path.exists(image_path):
    raise FileNotFoundError(f"Image file not found at {image_path}")
results = model(image_path, conf=0.5)

# Draw bounding boxes and labels
annotated_frame = results[0].plot()

# Show image in a window
cv2.imshow("Detection Result", annotated_frame)
cv2.waitKey(0)
cv2.destroyAllWindows()

# Save result
cv2.imwrite("result.jpg", annotated_frame)

print("✅ Detection complete. Saved as result.jpg")
