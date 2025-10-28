import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
import pickle

# Create sample training data
data = {
    "Study": [30, 60, 90, 120, 150, 45, 80, 100, 110, 20, 50, 130],
    "Tasks": [1, 2, 3, 4, 5, 1, 2, 3, 4, 0, 1, 5],
    "Focus": [40, 60, 75, 90, 95, 50, 65, 85, 92, 35, 55, 98],
    "Breaks": [5, 4, 3, 2, 1, 5, 4, 3, 2, 6, 5, 1],
    "Sleep": [5, 6, 7, 8, 8, 6, 7, 7, 8, 4, 5, 8],
}

df = pd.DataFrame(data)

# Define productivity label
def classify(row):
    score = (row["Study"] + row["Focus"] + row["Tasks"] * 10 + row["Sleep"] * 5) - (row["Breaks"] * 5)
    if score > 400:
        return "Productive"
    elif score > 250:
        return "Average"
    else:
        return "Low"

df["Label"] = df.apply(classify, axis=1)

#Train/Test Split
X = df[["Study", "Tasks", "Focus", "Breaks", "Sleep"]]
y = df["Label"]

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

#Train Model
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

#Evaluate Model
train_acc = model.score(X_train, y_train)
test_acc = model.score(X_test, y_test)

print("✅ Model trained and saved as model.pkl")
print(f"Train Accuracy: {train_acc}")
print(f"Test Accuracy: {test_acc}")

# Save Model
with open("model.pkl", "wb") as f:
    pickle.dump(model, f)
