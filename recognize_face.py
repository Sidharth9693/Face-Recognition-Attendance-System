import cv2
import os
import winsound
import time
import pandas as pd
from datetime import datetime
from deepface import DeepFace

# -------- SUBJECT INPUT --------
subject = input("Enter Subject Name: ").strip()
file_name = f"{subject}.xlsx"

# -------- CREATE FILE --------
if not os.path.exists(file_name):
    df = pd.DataFrame(columns=["Name", "Status", "Time", "Date", "Session"])
    df.to_excel(file_name, index=False)
    print(f"✅ Created file: {file_name}")

# -------- LOAD EXCEL --------
df = pd.read_excel(file_name)

# -------- DATE & SESSION LOGIC --------
today = datetime.now().strftime("%Y-%m-%d")

today_data = df[df["Date"] == today]

if today_data.empty:
    session = 1
else:
    session = today_data["Session"].max() + 1

print(f"📚 Session Number: {session}")

# -------- LOAD IMAGES --------
path = "images"
image_paths = []
classNames = []

print("🔄 Loading Images...")

for file in os.listdir(path):
    full_path = os.path.join(path, file)
    name = os.path.splitext(file)[0]

    image_paths.append(full_path)
    classNames.append(name)

print("✅ Loaded:", classNames)

# -------- MARK ATTENDANCE --------
def markAttendance(name):
    global df

    # 🔥 Prevent duplicate in SAME session
    if not ((df["Name"] == name) & (df["Date"] == today) & (df["Session"] == session)).any():

        time_now = datetime.now().strftime("%H:%M:%S")

        new_row = pd.DataFrame(
            [[name, "Present", time_now, today, session]],
            columns=["Name", "Status", "Time", "Date", "Session"]
        )

        df = pd.concat([df, new_row], ignore_index=True)
        df.to_excel(file_name, index=False)

        print(f"✅ {name} marked Present (Session {session})")

# -------- CAMERA --------
cap = cv2.VideoCapture(0)

last_unknown_time = 0
last_match_time = 0

while True:
    success, frame = cap.read()
    if not success:
        break

    detected_name = "Unknown"

    try:
        for i, img_path in enumerate(image_paths):
            result = DeepFace.verify(frame, img_path, enforce_detection=False)

            distance = result["distance"]
            print(f"{classNames[i]} → distance: {distance}")

            # 🔥 STRICT MATCH
            if result["verified"] and distance < 0.35:
                detected_name = classNames[i].lower()
                markAttendance(detected_name)
                break

    except Exception as e:
        print("Error:", e)

    current_time = time.time()

    # 🔴 UNKNOWN
    if detected_name == "Unknown":
        if current_time - last_unknown_time > 2:
            winsound.Beep(1000, 300)
            last_unknown_time = current_time

        cv2.putText(frame, "UNKNOWN", (50, 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 1,
                    (0, 0, 255), 2)

    # 🟢 KNOWN
    else:
        if current_time - last_match_time > 2:
            winsound.Beep(600, 300)
            last_match_time = current_time

        cv2.putText(frame, detected_name.upper(), (50, 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 1,
                    (0, 255, 0), 2)

    cv2.imshow("Smart Attendance System", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
