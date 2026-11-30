
---
title: CaloriQ – AI Food Nutrition Scanner
sdk: docker
app_port: 7860
pinned: false
---

<div align="center">

# 🥗 CaloriQ

### AI-Powered Food Recognition & Nutrition Analysis

**Scan. Analyze. Eat Smart.**

An intelligent food recognition and nutrition analysis
platform designed for Indian cuisine.

[![Live Demo](https://img.shields.io/badge/Live_Demo-Try_CaloriQ-16834B?style=for-the-badge&logo=rocket&logoColor=white)](https://caloriq-production-90cdc0ae.up.railway.app/)

![Railway](https://img.shields.io/badge/Deployed_on-Railway-0B0D0E?style=for-the-badge&logo=railway&logoColor=white)
![YOLO11s](https://img.shields.io/badge/Model-YOLO11s-111F68?style=for-the-badge)
![Classes](https://img.shields.io/badge/Food_Classes-22-16834B?style=for-the-badge)
![mAP50](https://img.shields.io/badge/Colab_mAP50-89.01%25-16834B?style=for-the-badge)

</div>

---

## 📌 About CaloriQ

CaloriQ is an AI-powered food recognition and nutrition
analysis application that detects multiple Indian food
items from a single image.

Powered by a custom-trained YOLO11s model, the system
provides estimated nutritional information, macronutrient
distribution, health indicators, and dietary recommendations.

The project aims to make everyday nutrition tracking
simpler, smarter, and more accessible.

## 🌐 Live Application

**Experience CaloriQ directly in your browser.**

🔗 [Launch CaloriQ](https://caloriq-production-90cdc0ae.up.railway.app/)

No local installation required.

---

## 📸 Application Screenshots

### 01 — Homepage & Food Scanner

Upload a food image from your gallery or capture
a meal using your device camera.

<div align="center">
  <img src="screenshots/homepage.jpg"
       alt="CaloriQ Homepage"
       width="800">
</div>

### 02 — AI Food Detection

YOLO11s identifies food items using bounding boxes,
class labels, and detection confidence scores.

<div align="center">
  <img src="screenshots/food-detection.jpg"
       alt="CaloriQ Food Detection"
       width="650">
</div>

### 03 — Nutrition Analysis & Health Insights

Explore estimated nutritional values, macronutrient
distribution, health indicators, and food recommendations.

<div align="center">
  <img src="screenshots/nutrition-analysis.jpg"
       alt="CaloriQ Nutrition Analysis"
       width="650">
</div>

---

## ✨ Key Features

- AI-powered Indian food recognition
- Multi-object food detection
- Camera and gallery image upload
- Support for 22 Indian food categories
- Calorie and macronutrient estimation
- Protein, carbohydrates, fats, fiber, and sugar analysis
- Detection confidence visualization
- Interactive macronutrient charts
- Color-coded health indicators
- Food-based dietary recommendations
- Scan history
- Responsive user interface
- Light and dark mode
- Cloud deployment

---

## 🛠️ Tech Stack

<div align="center">

### Artificial Intelligence & Computer Vision

![YOLO](https://img.shields.io/badge/YOLO11s-111F68?style=for-the-badge&logo=ultralytics&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-EE4C2C?style=for-the-badge&logo=pytorch&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-013243?style=for-the-badge&logo=numpy&logoColor=white)

### Backend & Database

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-000000?style=for-the-badge&logo=flask&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)

### Frontend Development

![HTML5](https://img.shields.io/badge/HTML5-E34F26?style=for-the-badge&logo=html5&logoColor=white)
![CSS3](https://img.shields.io/badge/CSS3-1572B6?style=for-the-badge&logo=css3&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)

### Model Training & Deployment

![Google Colab](https://img.shields.io/badge/Google_Colab-F9AB00?style=for-the-badge&logo=googlecolab&logoColor=black)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![Railway](https://img.shields.io/badge/Railway-0B0D0E?style=for-the-badge&logo=railway&logoColor=white)
![Git](https://img.shields.io/badge/Git-F05032?style=for-the-badge&logo=git&logoColor=white)
![GitHub](https://img.shields.io/badge/GitHub-181717?style=for-the-badge&logo=github&logoColor=white)

</div>

---

## 📊 Model Performance

| Parameter | Details |
| :--- | :--- |
| Model Architecture | YOLO11s |
| Detection Type | Multi-Object Detection |
| Supported Food Classes | 22 |
| Training Approach | Transfer Learning & Fine-Tuning |
| Reported mAP50 | 88.60% |
| Colab mAP50 | 89.01% |
| Training Environment | Google Colab GPU |
| Backend Framework | Flask |
| Deployment Platform | Railway |

> mAP50 measures object detection performance at
> an Intersection over Union threshold of 0.50.

---

## ⚙️ System Architecture

```mermaid
flowchart TD
    A[Camera or Gallery Upload] --> B[Flask Backend]
    B --> C[Image Preprocessing]
    C --> D[YOLO11s Detection Model]
    D --> E[Food Classes and Confidence]
    E --> F[Nutrition Reference Data]
    F --> G[Nutrition Estimation]
    G --> H[Health Indicators]
    G --> I[Macronutrient Visualization]
    H --> J[Recommendations]
    I --> K[Results Dashboard]
    J --> K
    K --> L[Scan History]
```

---

## 🩺 Health Indicators

| Indicator | Meaning |
| :--- | :--- |
| 🟢 Green — Better Choice | Generally favorable nutritional profile |
| 🔵 Blue — Moderate | Suitable in moderation depending on the overall diet |
| 🔴 Red — High / Limit | Nutritional characteristics that may warrant limiting |

---

## 🚀 Run Locally

### Step 1 — Create Virtual Environment

```bash
python -m venv .venv
```

### Step 2 — Activate Environment

**Windows**

```bash
.venv\Scripts\activate
```

**Linux / macOS**

```bash
source .venv/bin/activate
```

### Step 3 — Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4 — Start Application

```bash
python run.py
```

Open your browser:

http://127.0.0.1:5000

---

## 🔮 Future Scope

- Expansion of regional Indian food categories
- Hybrid AI integration using multimodal AI APIs
- Automatic portion size estimation
- Verified nutritional database integration
- Personalized dietary recommendations
- Improved recognition of visually similar dishes
- Mobile application development
- Continuous learning through user feedback

---

## ⚠️ Disclaimer

CaloriQ provides estimated nutritional information
based on food detection and reference serving values.

Actual nutritional values may vary depending on
ingredients, cooking methods, portion sizes, and food variety.

The application is intended for educational and general
nutritional awareness purposes, not medical diagnosis.

---

<div align="center">

### CaloriQ

**Scan. Analyze. Eat Smart.**

[![Try CaloriQ](https://img.shields.io/badge/Explore_CaloriQ-16834B?style=for-the-badge&logo=rocket&logoColor=white)](https://caloriq-production-90cdc0ae.up.railway.app/)

</div>
