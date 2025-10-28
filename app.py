from flask import Flask, render_template, request, redirect
import pandas as pd
import pickle
import os
from groq import Groq
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)

with open("model.pkl", "rb") as f:
    model = pickle.load(f)

DATA_FILE = "data.csv"

groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))
print("Groq Key Loaded:", os.getenv("GROQ_API_KEY"))

def generate_summary(df):
    if df.empty:
        return "No data available yet. Start tracking your progress today!"

    latest = df.tail(1).iloc[0]
    date = latest["Date"]
    study = latest["Study"]
    focus = latest["Focus"]
    tasks = latest["Tasks"]
    sleep = latest["Sleep"]
    label = latest["Label"]

    prompt = f"""
    You are an encouraging productivity coach.
    Based on this data:
    Date: {date}
    Study Minutes: {study}
    Tasks Completed: {tasks}
    Focus Score: {focus}
    Sleep Hours: {sleep}
    Day Label: {label}

    Write a short motivational summary (3–4 lines) to inspire the user.
    """

    try:
        response = groq_client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "user", "content": prompt}],
        )
        return response.choices[0].message.content.strip()

    except Exception as e:
        print("Groq API Error:", e)
        return "AI summary unavailable due to API error."

@app.route("/")
def index():
    if os.path.exists(DATA_FILE):
        df = pd.read_csv(DATA_FILE)
        last7 = df.tail(7).to_dict(orient="records")
        summary = generate_summary(df)
    else:
        df = pd.DataFrame(columns=["Date", "Study", "Tasks", "Focus", "Breaks", "Sleep", "Label"])
        last7 = []
        summary = "No data available yet. Start tracking your progress today!"

    return render_template("index.html", rows=last7, summary=summary)

@app.route("/add", methods=["POST"])
def add_entry():
    date = request.form["date"]
    study = float(request.form["study"])
    tasks = int(request.form["tasks"])
    focus = int(request.form["focus"])
    breaks = int(request.form["breaks"])
    sleep = float(request.form["sleep"])

    label = model.predict([[study, tasks, focus, breaks, sleep]])[0]

    new_row = pd.DataFrame(
        [[date, study, tasks, focus, breaks, sleep, label]],
        columns=["Date", "Study", "Tasks", "Focus", "Breaks", "Sleep", "Label"]
    )

    if os.path.exists(DATA_FILE):
        df = pd.read_csv(DATA_FILE)

        if date in df["Date"].values:
            df.loc[df["Date"] == date, ["Study", "Tasks", "Focus", "Breaks", "Sleep", "Label"]] = [
                study, tasks, focus, breaks, sleep, label
            ]
        else:
            df = pd.concat([df, new_row], ignore_index=True)
    else:
        df = new_row

    df.to_csv(DATA_FILE, index=False)
    return redirect("/")

@app.route("/reset", methods=["POST"])
def reset_data():
    if os.path.exists(DATA_FILE):
        os.remove(DATA_FILE)
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)
