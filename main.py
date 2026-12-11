import ctypes
import time
import cv2
from hand_tracker import HandTracker
from gesture_controller import GestureController

CAM_W, CAM_H = 640, 480
WINDOW_NAME = "GestureFlow (Ctrl+Shift+Q or X to Quit)"

# Windows virtual key codes for global kill shortcut (Ctrl + Shift + Q)
VK_CONTROL = 0x11
VK_SHIFT = 0x10
VK_Q = 0x51


def is_global_quit_pressed():
    user32 = ctypes.windll.user32
    ctrl = (user32.GetAsyncKeyState(VK_CONTROL) & 0x8000) != 0
    shift = (user32.GetAsyncKeyState(VK_SHIFT) & 0x8000) != 0
    q_key = (user32.GetAsyncKeyState(VK_Q) & 0x8000) != 0
    return ctrl and shift and q_key


def draw_hud(frame, fps, locked, action_text, hold_progress=0.0):
    cv2.rectangle(frame, (0, 0), (CAM_W, 42), (24, 24, 28), -1)
    cv2.line(frame, (0, 42), (CAM_W, 42), (70, 70, 80), 1)

    status_text = "LOCKED" if locked else "ACTIVE"
    status_color = (70, 70, 240) if locked else (80, 220, 120)

    cv2.putText(frame, f"STATUS: {status_text}", (14, 27), cv2.FONT_HERSHEY_SIMPLEX, 0.6, status_color, 2)
    cv2.putText(frame, f"ACTION: {action_text}", (220, 27), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (230, 230, 230), 1)
    cv2.putText(frame, f"FPS: {int(fps)}", (CAM_W - 95, 27), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (180, 180, 190), 1)

    if hold_progress > 0:
        bar_w = int(CAM_W * min(1.0, hold_progress))
        cv2.rectangle(frame, (0, 43), (bar_w, 48), (0, 200, 255), -1)


def main():
    cap = cv2.VideoCapture(0)
    cap.set(3, CAM_W)
    cap.set(4, CAM_H)

    tracker = HandTracker(model_path="hand_landmarker.task")
    controller = GestureController(cam_w=CAM_W, cam_h=CAM_H)

    prev_frame_time = 0

    try:
        while True:
            if is_global_quit_pressed():
                break

            success, frame = cap.read()
            if not success:
                break

            frame = cv2.flip(frame, 1)
            now = time.time()
            fps = 1 / (now - prev_frame_time) if prev_frame_time > 0 else 0
            prev_frame_time = now

            landmarks = tracker.detect(frame, int(now * 1000))
            hold_progress = 0.0

            if landmarks:
                tracker.draw_skeleton(frame, landmarks, is_locked=controller.is_locked)
                state = tracker.get_hand_state(landmarks, CAM_W, CAM_H)
                hold_progress = controller.process(state, now)
            else:
                controller.reset_hold()

            is_locked, current_action = controller.get_status(now)
            draw_hud(frame, fps, is_locked, current_action, hold_progress)

            cv2.imshow(WINDOW_NAME, frame)

            key = cv2.waitKey(1) & 0xFF
            if key == ord("q") or key == 27:
                break

            # Camera window ke top-right 'X' button se close karne ke liye
            if cv2.getWindowProperty(WINDOW_NAME, cv2.WND_PROP_VISIBLE) < 1:
                break
    finally:
        tracker.close()
        cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()