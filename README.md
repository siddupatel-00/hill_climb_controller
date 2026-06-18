# Hill Climb Racing Gesture Controller

This standalone Python project uses a webcam feed to recognize hand gestures in real-time and translate them into keystrokes to control games like **Hill Climb Racing**.

---

## Features
- **GAS (Accelerate / Lean Right)**: Fully open hand (all 5 fingers extended) simulates holding down the **Right Arrow** key.
- **BRAKE (Slow down / Lean Left)**: Closed fist (0 fingers extended) simulates holding down the **Left Arrow** key.
- **NEUTRAL**: A relaxed hand, partial fingers, or no hand detected releases both keys.
- **Real-time Status Overlay**: Displays current command state and hand tracking skeleton on the live video stream.

---

## Setup Instructions

### 1. Create a Python Virtual Environment (Recommended)
Open your terminal, navigate to this project folder, and run:
```bash
python3 -m venv venv
```

### 2. Activate the Virtual Environment
- **macOS / Linux**:
  ```bash
  source venv/bin/activate
  ```
- **Windows**:
  ```cmd
  venv\Scripts\activate
  ```

### 3. Install Dependencies
Run the following command to install the required libraries:
```bash
pip install -r requirements.txt
```

---

## Running the Controller

1. Run the controller script:
   ```bash
   python controller.py
   ```
2. A window named **"Hill Climb Controller"** will pop up showing your webcam feed.
3. Position this window so it doesn't block your game window (e.g. side-by-side or on a second screen).
4. Select/click your game window to make it the active, focused window. (Simulated keypresses are sent to the currently focused window on the system).
5. Use gestures in front of the webcam to play!
6. To exit, select the webcam window and press **`q`**.

---

## macOS Configuration & Troubleshooting

### Accessibility Permissions (Critical)
Because macOS restricts applications from simulating keyboard inputs for safety, you **must** grant Accessibility permission to the terminal or IDE you are running this script from.

If the keys do not register in-game:
1. Open **System Settings** on your Mac.
2. Search for or navigate to **Privacy & Security > Accessibility**.
3. Look for your terminal application (e.g., `Terminal`, `iTerm`, `VS Code`, etc.) in the list.
4. Toggle the switch to **ON** to allow it to control your computer.
5. Restart your terminal application and launch the script again.

### Camera Permissions
Ensure that you grant Camera permission to the terminal or IDE when prompted. If it is blocked, OpenCV will not be able to read frames. You can verify and adjust this under **System Settings > Privacy & Security > Camera**.
