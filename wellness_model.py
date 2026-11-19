import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score

FEATURES = ["sleep_hours","study_hours","exercise_minutes","stress_level",
            "screen_hours","study_breaks","mood_score","deadline_pressure"]
LABELS = ["Balanced", "Needs attention", "High strain pattern"]

def create_demo_dataset(n=2400, seed=42):
    """Generate transparent synthetic demonstration data; not real student records."""
    rng = np.random.default_rng(seed)
    sleep = np.clip(rng.normal(7, 1.5, n), 2, 12)
    study = np.clip(rng.normal(6, 2.5, n), 0, 16)
    exercise = np.clip(rng.gamma(2.0, 18, n), 0, 180)
    stress = rng.integers(1, 11, n)
    screen = np.clip(rng.normal(4, 2, n), 0, 12)
    breaks = rng.integers(0, 10, n)
    mood = rng.integers(1, 11, n)
    pressure = rng.integers(0, 3, n)
    # Transparent illustrative proxy label, not a clinical ground truth.
    strain = (sleep < 6).astype(int)*2 + (study >= 9).astype(int) + (exercise < 15).astype(int) + \
             (stress >= 8).astype(int)*2 + (screen >= 7).astype(int) + (breaks <= 1).astype(int) + \
             (mood <= 3).astype(int) + (pressure == 2).astype(int)
    y = np.where(strain >= 6, 2, np.where(strain >= 3, 1, 0))
    X = np.column_stack([sleep,study,exercise,stress,screen,breaks,mood,pressure])
    return X, y

def train_model():
    X,y = create_demo_dataset()
    X_train,X_test,y_train,y_test = train_test_split(X,y,test_size=0.25,random_state=42,stratify=y)
    model = RandomForestClassifier(n_estimators=160, max_depth=8, random_state=42, class_weight="balanced")
    model.fit(X_train,y_train)
    pred = model.predict(X_test)
    metrics = {
        "accuracy": accuracy_score(y_test,pred),
        "precision": precision_score(y_test,pred,average="macro",zero_division=0),
        "recall": recall_score(y_test,pred,average="macro",zero_division=0),
        "f1": f1_score(y_test,pred,average="macro",zero_division=0)
    }
    return model, metrics

def predict_wellness(model, data):
    row = np.array([[data[k] for k in FEATURES]])
    pred = int(model.predict(row)[0])
    probs = model.predict_proba(row)[0]
    # Transparent wellness balance heuristic for readable feedback; not a clinical score.
    sleep_part = np.clip(data["sleep_hours"]/8,0,1)*25
    activity_part = np.clip(data["exercise_minutes"]/30,0,1)*15
    stress_part = (11-data["stress_level"])/10*20
    mood_part = data["mood_score"]/10*15
    break_part = np.clip(data["study_breaks"]/4,0,1)*10
    workload_part = (1-np.clip(data["study_hours"]/14,0,1))*10
    screen_part = (1-np.clip(data["screen_hours"]/10,0,1))*5
    score = int(round(np.clip(sleep_part+activity_part+stress_part+mood_part+break_part+workload_part+screen_part,0,100)))
    descriptions = {
        0: "Your current inputs show a comparatively balanced pattern across the indicators entered.",
        1: "Some of your current habits may be putting pressure on your recovery. A few small adjustments may help.",
        2: "Several entered indicators suggest a high-strain pattern today. Consider reducing pressure where possible and reaching out to someone you trust or a qualified professional if distress persists."
    }
    return {"risk_level": LABELS[pred], "class_id": pred, "confidence": float(probs[pred]),
            "wellness_score": score, "explanation": descriptions[pred]}
