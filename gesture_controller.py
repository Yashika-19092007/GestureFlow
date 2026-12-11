import math
import os
import time
import winsound
import pyautogui


class GestureController:
    def __init__(self, cam_w=640, cam_h=480, smoothening=5, lock_hold_duration=1.2, screenshot_dir="screenshots"):
        pyautogui.FAILSAFE = False
        self.cam_w = cam_w
        self.cam_h = cam_h
        self.screen_w, self.screen_h = pyautogui.size()
        self.smoothening = smoothening
        self.lock_hold_duration = lock_hold_duration
        self.screenshot_dir = screenshot_dir
        os.makedirs(self.screenshot_dir, exist_ok=True)

        self.prev_x = 0
        self.prev_y = 0

        self.last_scroll_time = 0
        self.last_click_time = 0
        self.last_media_time = 0
        self.last_arrow_time = 0
        self.last_shot_time = 0

        self.is_locked = False
        self.pinky_hold_start = None
        self.current_action = "READY"
        self.action_display_until = 0

    def _set_action(self, label, now, duration=0.8):
        self.current_action = label
        self.action_display_until = now + duration

    @staticmethod
    def _play_feedback_sound(locked):
        # Windows built-in beep (non-blocking feel with very short duration)
        if locked:
            winsound.Beep(500, 140)   # Single low tone = Locked
        else:
            winsound.Beep(850, 90)    # Double rising tone = Active
            winsound.Beep(1200, 110)

    def reset_hold(self):
        self.pinky_hold_start = None

    def get_status(self, now):
        if now > self.action_display_until:
            self.current_action = "SLEEPING" if self.is_locked else "READY"
        return self.is_locked, self.current_action

    def process(self, state, now):
        hold_progress = 0.0

        index_up = state["index_up"]
        middle_up = state["middle_up"]
        ring_up = state["ring_up"]
        pinky_up = state["pinky_up"]
        thumb_ext = state["thumb_extended"]
        thumb_diff_x = state["thumb_diff_x"]
        x1, y1 = state["index_pos"]
        tx, ty = state["thumb_pos"]

        # 0. Lock / Unlock toggle (Pinky finger 1.2s hold + Audio Beep)
        if pinky_up and not index_up and not middle_up and not ring_up and not thumb_ext:
            if self.pinky_hold_start is None:
                self.pinky_hold_start = now
            elapsed = now - self.pinky_hold_start
            hold_progress = elapsed / self.lock_hold_duration
            self._set_action("HOLDING LOCK...", now, 0.2)

            if elapsed >= self.lock_hold_duration:
                self.is_locked = not self.is_locked
                self.pinky_hold_start = None
                hold_progress = 0.0
                self._set_action("SYSTEM LOCKED" if self.is_locked else "SYSTEM UNLOCKED", now, 1.2)
                self._play_feedback_sound(self.is_locked)
                time.sleep(0.25)
            return hold_progress

        self.pinky_hold_start = None

        if self.is_locked:
            return hold_progress

        # 1. Quick Screenshot (Thumb + Pinky)
        if thumb_ext and pinky_up and not index_up and not middle_up and not ring_up:
            if (now - self.last_shot_time) > 2.0:
                filename = os.path.join(self.screenshot_dir, f"capture_{int(now)}.png")
                pyautogui.screenshot(filename)
                self.last_shot_time = now
                self._set_action("SCREENSHOT SAVED", now, 1.2)
                winsound.Beep(1000, 80)

        # 2. Play / Pause (Open Palm)
        elif thumb_ext and index_up and middle_up and ring_up and pinky_up:
            if (now - self.last_media_time) > 1.2:
                pyautogui.press("space")
                self.last_media_time = now
                self._set_action("PLAY / PAUSE", now, 1.0)

        # 3. Mute / Unmute (Index + Pinky)
        elif index_up and pinky_up and not middle_up and not ring_up:
            if (now - self.last_media_time) > 1.2:
                pyautogui.press("volumemute")
                self.last_media_time = now
                self._set_action("MUTE / UNMUTE", now, 1.0)

        # 4. Scroll Up / Previous Reel (3 Fingers)
        elif index_up and middle_up and ring_up and not pinky_up:
            if (now - self.last_scroll_time) > 0.65:
                pyautogui.press("up")
                self.last_scroll_time = now
                self._set_action("SCROLL UP", now, 0.6)

        # 5. Scroll Down / Next Reel (2 Fingers)
        elif index_up and middle_up and not ring_up and not pinky_up:
            if (now - self.last_scroll_time) > 0.65:
                pyautogui.press("down")
                self.last_scroll_time = now
                self._set_action("SCROLL DOWN", now, 0.6)

        # 6. Cursor Move + Pinch Click (Index Finger)
        elif index_up and not middle_up and not ring_up and not pinky_up:
            screen_x = int((x1 - 100) * self.screen_w / (self.cam_w - 200))
            screen_y = int((y1 - 80) * self.screen_h / (self.cam_h - 160))
            screen_x = max(0, min(self.screen_w - 1, screen_x))
            screen_y = max(0, min(self.screen_h - 1, screen_y))

            curr_x = self.prev_x + (screen_x - self.prev_x) / self.smoothening
            curr_y = self.prev_y + (screen_y - self.prev_y) / self.smoothening
            pyautogui.moveTo(curr_x, curr_y)
            self.prev_x, self.prev_y = curr_x, curr_y
            self._set_action("CURSOR", now, 0.2)

            dist = math.hypot(tx - x1, ty - y1)
            if dist < 30 and (now - self.last_click_time) > 0.6:
                pyautogui.click()
                self.last_click_time = now
                self._set_action("LEFT CLICK", now, 0.7)

        # 7. Left / Right Navigation (Thumb only)
        elif not index_up and not middle_up and not ring_up and not pinky_up and thumb_ext:
            if (now - self.last_arrow_time) > 0.7:
                if thumb_diff_x < -0.055:
                    pyautogui.press("left")
                    self.last_arrow_time = now
                    self._set_action("LEFT (-5s)", now, 0.7)
                elif thumb_diff_x > 0.055:
                    pyautogui.press("right")
                    self.last_arrow_time = now
                    self._set_action("RIGHT (+5s)", now, 0.7)

        return hold_progress