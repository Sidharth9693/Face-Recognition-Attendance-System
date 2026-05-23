import cv2
import numpy as np
import os

if not os.path.exists("images"):
    os.makedirs("images")

cam = cv2.VideoCapture(0)

name = input("Enter person name: ")

print("📸 Press 's' to capture | 'q' to quit")

while True:
    ret, frame = cam.read()

    if not ret:
        print("❌ Camera error")
        break

    cv2.imshow("Capture", frame)

    key = cv2.waitKey(1)

    if key == ord('s'):
        img = np.array(frame)

        # Fix format
        if img.dtype != np.uint8:
            img = img.astype(np.uint8)

        if len(img.shape) == 2:
            img = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
        elif img.shape[2] == 4:
            img = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)

        img = cv2.resize(img, (500, 500))
        img = np.ascontiguousarray(img)

        cv2.imwrite(f"images/{name}.png", img)

        print("✅ Image Saved Successfully")
        break

    elif key == ord('q'):
        break

cam.release()
cv2.destroyAllWindows()