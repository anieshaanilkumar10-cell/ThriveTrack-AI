def make_recommendations(data, result):
    suggestions = []
    if data["sleep_hours"] < 7:
        suggestions.append("If possible, protect a consistent sleep window tonight; avoid trying to recover sleep by pushing bedtime even later.")
    else:
        suggestions.append("Keep your sleep and wake times reasonably consistent.")
    if data["study_hours"] >= 8 or data["study_breaks"] <= 1:
        suggestions.append("Break study into focused sessions and add short movement or eye-rest breaks.")
    if data["exercise_minutes"] < 20:
        suggestions.append("Try a gentle 10–20 minute walk or stretching session if it feels comfortable.")
    if data["stress_level"] >= 7:
        suggestions.append("Try a brief grounding or slow-breathing exercise, and consider talking with someone you trust.")
    if data["screen_hours"] >= 7:
        suggestions.append("Take screen breaks and consider a low-screen wind-down before sleep.")
    if data["mood_score"] <= 3:
        suggestions.append("Choose one small manageable task and connect with a trusted person; seek professional support if low mood continues or feels overwhelming.")
    if data["deadline_pressure"] == 2:
        suggestions.append("Prioritize the next essential academic task and schedule realistic breaks rather than attempting to do everything at once.")
    if not suggestions:
        suggestions.append("Your entered routine looks reasonably balanced. Keep the habits that are working and make time for recovery.")
    return suggestions[:6]
