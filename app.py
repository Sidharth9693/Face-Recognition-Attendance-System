from flask import Flask, render_template, request, jsonify
import subprocess
import pandas as pd
import os

app = Flask(__name__)

# ---------- ROUTES ----------
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/teacher')
def teacher():
    return render_template('teacher.html')

@app.route('/student')
def student():
    return render_template('student.html')

# ---------- START ATTENDANCE ----------
@app.route('/start_attendance', methods=['POST'])
def start_attendance():
    subject = request.json.get("subject")

    try:
        subprocess.Popen(
            ["python", "recognize_face.py"],
            stdin=subprocess.PIPE,
            text=True
        ).communicate(input=subject + "\n")

        return jsonify({"message": f"Attendance started for {subject}"})

    except Exception as e:
        return jsonify({"error": str(e)})

# ---------- LIVE ATTENDANCE ----------
@app.route('/get_attendance', methods=['POST'])
def get_attendance():
    subject = request.json.get("subject")
    file_name = f"{subject}.xlsx"

    if not os.path.exists(file_name):
        return jsonify({"data": []})

    df = pd.read_excel(file_name)
    recent = df.tail(10).to_dict(orient="records")

    return jsonify({"data": recent})

# ---------- RUN ----------
if __name__ == '__main__':
    app.run(debug=True)