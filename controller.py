import cv2
import time
import sys
from cvzone.HandTrackingModule import HandDetector
from pynput.keyboard import Key, Controller as KeyboardController
from pynput.mouse import Button, Controller as MouseController, Listener as MouseListener

# Initialize input controllers
try:
    keyboard = KeyboardController()
    mouse = MouseController()
except Exception as e:
    print(f"Error initializing input controllers: {e}")
    print("This might be due to missing Accessibility permissions on macOS.")
    sys.exit(1)

# State variables to track inputs
is_gas_pressed = False
is_brake_pressed = False

def count_fingers_robust(hand):
    """
    Robust, orientation-independent, and hand-type independent finger counting.
    Works for both Left and Right hands equally without flipping issues.
    """
    lmList = hand["lmList"]
    fingers = []

    # 1. Four fingers (Index, Middle, Ring, Pinky)
    # Check if finger tip is further from the wrist than its PIP joint.
    # 0: Wrist, Tips: [8, 12, 16, 20], PIP joints: [6, 10, 14, 18]
    for tip, pip in [(8, 6), (12, 10), (16, 14), (20, 18)]:
        d_tip = ((lmList[0][0] - lmList[tip][0])**2 + (lmList[0][1] - lmList[tip][1])**2)**0.5
        d_pip = ((lmList[0][0] - lmList[pip][0])**2 + (lmList[0][1] - lmList[pip][1])**2)**0.5
        if d_tip > d_pip * 1.15:
            fingers.append(1)
        else:
            fingers.append(0)

    # 2. Thumb
    # Compute distance between thumb tip (4) and index knuckle (5).
    # Normalize it by hand scale (distance from wrist 0 to middle knuckle 9).
    d_thumb_index = ((lmList[4][0] - lmList[5][0])**2 + (lmList[4][1] - lmList[5][1])**2)**0.5
    d_scale = ((lmList[0][0] - lmList[9][0])**2 + (lmList[0][1] - lmList[9][1])**2)**0.5
    
    thumb_ratio = d_thumb_index / d_scale
    if thumb_ratio > 0.62:
        fingers.insert(0, 1)
    else:
        fingers.insert(0, 0)
        
    return fingers

def update_controls(fingers_count, hand_detected, control_mode, gas_coords=None, brake_coords=None):
    """
    Updates either keyboard keypresses or mouse clicks based on gesture state.
    """
    global is_gas_pressed, is_brake_pressed

    # Determine desired action
    target_gas = False
    target_brake = False

    if hand_detected:
        if fingers_count == 5:
            target_gas = True
        elif fingers_count == 0:
            target_brake = True

    if control_mode == "1":
        # ==========================================
        # MODE 1: KEYBOARD MODE (Arrow Keys)
        # ==========================================
        # 1. Update Gas (Right Arrow)
        if target_gas != is_gas_pressed:
            if target_gas:
                if is_brake_pressed:
                    keyboard.release(Key.left)
                    is_brake_pressed = False
                    print("[KEY] Brake (Left Arrow) RELEASED")
                keyboard.press(Key.right)
                print("[KEY] Gas (Right Arrow) PRESSED")
            else:
                keyboard.release(Key.right)
                print("[KEY] Gas (Right Arrow) RELEASED")
            is_gas_pressed = target_gas

        # 2. Update Brake (Left Arrow)
        if target_brake != is_brake_pressed:
            if target_brake:
                if is_gas_pressed:
                    keyboard.release(Key.right)
                    is_gas_pressed = False
                    print("[KEY] Gas (Right Arrow) RELEASED")
                keyboard.press(Key.left)
                print("[KEY] Brake (Left Arrow) PRESSED")
            else:
                keyboard.release(Key.left)
                print("[KEY] Brake (Left Arrow) RELEASED")
            is_brake_pressed = target_brake

    else:
        # ==========================================
        # MODE 2: MOUSE CLICK MODE (Pedals)
        # ==========================================
        # 1. Update Gas Pedal Click
        if target_gas != is_gas_pressed:
            if target_gas:
                if is_brake_pressed:
                    mouse.release(Button.left)
                    is_brake_pressed = False
                    print("[MOUSE] Brake Pedal Click RELEASED")
                mouse.position = gas_coords
                mouse.press(Button.left)
                print(f"[MOUSE] Gas Pedal Click PRESSED at {gas_coords}")
            else:
                mouse.release(Button.left)
                print("[MOUSE] Gas Pedal Click RELEASED")
            is_gas_pressed = target_gas
        elif is_gas_pressed:
            # Keep cursor locked to gas pedal coordinate while holding
            mouse.position = gas_coords

        # 2. Update Brake Pedal Click
        if target_brake != is_brake_pressed:
            if target_brake:
                if is_gas_pressed:
                    mouse.release(Button.left)
                    is_gas_pressed = False
                    print("[MOUSE] Gas Pedal Click RELEASED")
                mouse.position = brake_coords
                mouse.press(Button.left)
                print(f"[MOUSE] Brake Pedal Click PRESSED at {brake_coords}")
            else:
                mouse.release(Button.left)
                print("[MOUSE] Brake Pedal Click RELEASED")
            is_brake_pressed = target_brake
        elif is_brake_pressed:
            # Keep cursor locked to brake pedal coordinate while holding
            mouse.position = brake_coords

def release_all_controls(control_mode):
    """Release any active keyboard buttons or mouse clicks on exit."""
    global is_gas_pressed, is_brake_pressed
    if control_mode == "1":
        if is_gas_pressed:
            keyboard.release(Key.right)
            print("[KEY] Gas RELEASED on exit")
        if is_brake_pressed:
            keyboard.release(Key.left)
            print("[KEY] Brake RELEASED on exit")
    else:
        if is_gas_pressed or is_brake_pressed:
            mouse.release(Button.left)
            print("[MOUSE] Pedal click RELEASED on exit")
    is_gas_pressed = False
    is_brake_pressed = False

def calibrate_pedals():
    """
    Calibrates the pedal screen positions by listening to the first two left clicks.
    Includes a time-based debounce to prevent single-clicks registering twice.
    """
    coords = []
    click_count = 0
    last_click_time = 0

    print("\n" + "="*50)
    print("         MOUSE PEDAL CALIBRATION")
    print("="*50)
    print("Instructions:")
    print("  1. Click once on the GAS pedal in your game window.")
    print("  2. Wait 1 second, then click once on the BRAKE pedal.")
    print("-"*50)
    print("Waiting for clicks...\n")

    def on_click(x, y, button, pressed):
        nonlocal click_count, last_click_time
        if pressed and button == Button.left:
            current_time = time.time()
            # Prevent double-click registering both clicks at once
            if current_time - last_click_time < 0.7:
                return
            last_click_time = current_time

            click_count += 1
            coords.append((int(x), int(y)))
            if click_count == 1:
                print(f"-> Registered GAS pedal position: ({int(x)}, {int(y)})")
                print("Wait 1 second... Now click on the BRAKE pedal...")
            elif click_count == 2:
                print(f"-> Registered BRAKE pedal position: ({int(x)}, {int(y)})\n")
                return False  # Stop the listener

    with MouseListener(on_click=on_click) as listener:
        listener.join()

    return coords[0], coords[1]

def main():
    print("\n" + "="*60)
    print("       Hill Climb Racing Gesture Controller")
    print("="*60)
    print("Choose Control Mode:")
    print("  [1] Keyboard Mode (Simulates Left/Right Arrow keys)")
    print("  [2] Mouse Touch Emulation (Simulates mouse clicks on pedals)")
    print("="*60)

    control_mode = "1"
    while True:
        choice = input("Select mode (1 or 2): ").strip()
        if choice in ["1", "2"]:
            control_mode = choice
            break
        print("Invalid choice. Please enter 1 or 2.")

    gas_coords = None
    brake_coords = None
    if control_mode == "2":
        gas_coords, brake_coords = calibrate_pedals()

    # Initialize webcam
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Error: Could not access webcam. Please check connection and permissions.")
        return

    cap.set(3, 640)
    cap.set(4, 480)

    # Initialize HandDetector
    detector = HandDetector(detectionCon=0.8, maxHands=1)

    print("\n" + "="*60)
    print("       Gesture Controller Active")
    print("="*60)
    print("Webcam feed opened. Press 'q' inside the video window to stop.")
    print("\nGESTURE GUIDE:")
    print("  - 5 Fingers Extended -> GAS")
    print("  - 0 Fingers Extended -> BRAKE")
    print("  - Other / No Hand    -> NEUTRAL")
    print("="*60 + "\n")

    while True:
        success, img = cap.read()
        if not success:
            print("Error: Failed to read frame from webcam.")
            break

        # Mirror image
        img = cv2.flip(img, 1)

        # Detect hand
        hands, img = detector.findHands(img, draw=True, flipType=False)

        hand_detected = False
        fingers_count = -1
        status_text = "NEUTRAL"
        status_color = (120, 120, 120)
        fingers = []

        if hands:
            hand_detected = True
            hand = hands[0]
            fingers = count_fingers_robust(hand)
            fingers_count = sum(fingers)

            if fingers_count == 5:
                status_text = "GAS (Accelerating)"
                status_color = (0, 200, 0)
            elif fingers_count == 0:
                status_text = "BRAKE / TILT"
                status_color = (0, 0, 220)
            else:
                status_text = f"NEUTRAL ({fingers_count} Fingers)"
                status_color = (120, 120, 120)

        # Update key/mouse outputs
        update_controls(fingers_count, hand_detected, control_mode, gas_coords, brake_coords)

        # UI Overlay
        overlay = img.copy()
        cv2.rectangle(overlay, (0, 0), (640, 100), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.6, img, 0.4, 0, img)

        mode_name = "KEYBOARD" if control_mode == "1" else "MOUSE CLICK"
        cv2.putText(img, f"STATUS: {status_text} | MODE: {mode_name}", (20, 40), 
                    cv2.FONT_HERSHEY_DUPLEX, 0.6, status_color, 1, cv2.LINE_AA)
        
        if hand_detected:
            cv2.putText(img, f"Fingers: {fingers} [T, I, M, R, P]", (20, 80), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.55, (220, 220, 220), 1, cv2.LINE_AA)
        else:
            cv2.putText(img, "No hand detected", (20, 80), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.55, (150, 150, 150), 1, cv2.LINE_AA)
        
        cv2.putText(img, "Press 'q' to Quit", (480, 40), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1, cv2.LINE_AA)

        # Show frame
        cv2.imshow("Hill Climb Controller", img)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    # Clean up
    print("\nShutting down controller...")
    release_all_controls(control_mode)
    cap.release()
    cv2.destroyAllWindows()
    print("Webcam released. Goodbye!")

if __name__ == "__main__":
    main()
