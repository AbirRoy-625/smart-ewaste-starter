import cv2

cap = cv2.VideoCapture(0)  # try default camera
if not cap.isOpened():
    print("❌ Camera not opening")
else:
    print("✅ Camera detected")
cap.release()