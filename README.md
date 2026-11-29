---
title: CaloriQ – AI Food Nutrition Scanner
emoji: 🍛
colorFrom: green
colorTo: blue
sdk: docker
app_port: 7860
pinned: false
---

# CaloriQ – AI-Powered Food Nutrition Scanner

Multi-dish Indian food detection, macronutrient estimation, and health scoring powered by **YOLO11s** (22 classes, `mAP50 = 0.886 / 0.8901 Colab`) and **Flask**.

## Run Locally
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate | Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt
python run.py
```
Open `http://127.0.0.1:5000` in your browser.
