# ThriveTrack AI — Student Wellness Assistant

A local Streamlit mini-project prototype that combines student lifestyle check-ins, a Random Forest classifier, personalized rule-based suggestions, habit streaks, reminders displayed in the app, and progress tracking.

## Run in VS Code (Windows)

1. Install Python 3.10 or newer.
2. Open this folder in VS Code.
3. Open Terminal → New Terminal.
4. Create a virtual environment:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   If PowerShell blocks activation, use Command Prompt:

   ```cmd
   .venv\Scripts\activate.bat
   ```

5. Install packages:

   ```bash
   python -m pip install -r requirements.txt
   ```

6. Start the app:

   ```bash
   python -m streamlit run app.py
   ```

7. The app opens in your browser, usually at `http://localhost:8501`.

## Main modules

- `app.py`: Streamlit interface and navigation.
- `wellness_model.py`: synthetic demonstration dataset, Random Forest training and metrics.
- `recommendations.py`: personalized recommendation rules.
- `database.py`: SQLite persistence for assessments and habit check-ins.

## Important academic limitation

No validated labelled student-wellbeing dataset was provided. The current model therefore uses a generated synthetic dataset and transparent illustrative rules to create demonstration labels. Accuracy, precision, recall and F1-score are calculated on a held-out test split, but they measure agreement with those synthetic rules only. They must not be presented as proof of real-world or clinical prediction performance.

The wellness balance score is an illustrative habit indicator, not a medical score. This app does not diagnose mental-health conditions. If a student is distressed or concerned about their health, the app encourages seeking support from a trusted person or qualified professional.

## Reminder limitation

This version shows reminder suggestions inside the app while it is open. It does not send background push notifications when the app is closed. A deployed version could add browser notifications or a scheduled notification service with user consent.
