# 🦾 ArcaneX (_Work In Progress_)
### Real-Time Augmented Reality Superhero Armour Simulator

ArcaneX is an experimental augmented reality application built with
Python, OpenCV, MediaPipe and NumPy.

The project transforms a live webcam feed into an interactive,
futuristic superhero armour experience using computer vision,
hand gesture recognition, body tracking and real-time visual effects.

ArcaneX is an ongoing personal software development project exploring
the intersection of computer vision, augmented reality, interactive
systems and human-computer interaction.

---

## 🚀 Features

### 🦾 Augmented Reality Armour
- Real-time body tracking using MediaPipe Pose.
- Futuristic red-and-gold mechanical armour overlays.
- Segmented arm and shoulder armour.
- Face-tracking helmet outlines with glowing cyan eyes.
- Animated chest energy reactor.

### ✋ Intelligent Hand Tracking
- Independent tracking of two hands.
- Mechanical finger and hand armour.
- Palm orientation detection.
- Energy emitters visible only when the palm faces the camera.
- Emitters dynamically shrink as fingers close.

### ⚡ Plasma Cannon System
- Independent left-hand and right-hand charging.
- Gesture-controlled plasma energy releases.
- Charging activation after a two-second fist hold.
- Plasma intensity increases with charging duration.
- Cyan electrical particles and animated energy effects.

### 💥 Ultimate Fusion
- Dual-hand charging.
- Dedicated fusion activation gesture.
- Combined energy calculation.
- Large plasma discharge based on accumulated energy.

### 🔴 Combat Overdrive
- Progressive charging states.
- High Energy warning after 10 seconds.
- Critical Energy warning after 15 seconds.
- Overdrive activation after 20 seconds.
- Red screen effects and controlled camera shake.
- Experimental facial gesture intensity detection.

### 🤖 Dual Viewing Modes
ArcaneX includes two viewing experiences:

**External Armour View**
- Displays the augmented reality suit.
- Shows mechanical gloves and palm emitters.
- Includes a futuristic system HUD.

**Internal Visor View**
- Experimental holographic helmet interface.
- Animated targeting graphics.
- Energy and fusion diagnostics.
- Futuristic blue interface elements.

Press `V` to switch between views.

---

## 🛠️ Technology Stack

| Technology | Purpose |
|------------|---------|
| Python | Application development |
| OpenCV | Webcam processing and visual effects |
| MediaPipe Hands | Hand landmark tracking |
| MediaPipe Pose | Body landmark tracking |
| MediaPipe Face Mesh | Facial landmark tracking |
| NumPy | Numerical processing and image manipulation |

---

## ⚙️ Installation

### Requirements

- Windows 11 or compatible operating system
- Python 3.11
- Webcam
- Required Python packages

### Setup

Clone or download the repository.

Open PowerShell in the project directory.

Create a virtual environment:

```powershell
py -3.11 -m venv .venv
```

Install dependencies:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Run ArcaneX:

```powershell
.\.venv\Scripts\python.exe main.py
```

Run with debugging enabled:

```powershell
.\.venv\Scripts\python.exe main.py --debug
```

---

## 🎮 Controls

| Control | Action |
|---------|--------|
| V | Switch between External and Internal views |
| D | Toggle debug mode |
| F | Toggle fullscreen |
| Q / Esc | Exit application |
| Close fist | Begin charging |
| Hold fist for 2+ seconds | Activate plasma charging |
| Open charged hand | Release plasma energy |
| Bring charged fists together | Activate Ultimate Fusion |
| Open both hands in Fusion Mode | Release combined energy |

---

## 📂 Project Structure

```text
ArcaneX/
│
├── main.py
├── camera.py
├── tracking.py
├── gestures.py
├── effects.py
├── suit_overlay.py
├── hud.py
├── visor_hud.py
├── breathing_detector.py
├── requirements.txt
└── README.md
```

---

## 🧪 Current Development Status

ArcaneX is an active prototype.

Core functionality includes:

- Real-time webcam tracking
- Mechanical armour overlays
- Gesture-controlled plasma effects
- Independent hand charging
- Dual-hand fusion
- Combat Overdrive
- External and Internal viewing modes

Some visual effects, tracking behaviours and interface components
are still being refined.

The Internal Visor is currently a simulated interface rather than
a true first-person helmet camera.

Facial gesture intensity is an experimental control mechanism,
not a measurement of a person's emotional state.

---

## 🗺️ Development Roadmap

- [ ] Improve mechanical armour realism.
- [ ] Refine the Internal Visor interface.
- [ ] Add directional plasma beams.
- [ ] Improve hand gesture stability.
- [ ] Optimize real-time performance.
- [ ] Add more detailed electrical charging effects.
- [ ] Improve interface responsiveness.
- [ ] Add project demonstration videos.

---

## 📸 Screenshots

Screenshots and demonstrations will be added as development progresses.

---

## 👨‍💻 Author

**Liyema Heleba**

Computer Science graduate and BSc Honours in Computing student.

Interested in software development, computer vision,
augmented reality and building interactive applications.

---

## 📌 Disclaimer

ArcaneX is an independent educational and experimental project.

The armour and energy effects are simulated visual experiences
created using computer vision and augmented reality techniques.
