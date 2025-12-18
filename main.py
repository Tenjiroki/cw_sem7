import cv2
import numpy as np
import time

WIDTH, HEIGHT = 640, 480
ZOOM_FACTOR = 2.0 

class ProTracker:
    def __init__(self):
        self.tracker = None
        self.pan, self.tilt = 90.0, 90.0
        self.pid_x = {"p": 0.12, "i": 0.005, "d": 0.03, "prev": 0, "int": 0}
        self.pid_y = {"p": 0.12, "i": 0.005, "d": 0.03, "prev": 0, "int": 0}
        self.error_history = []
        self.is_recording = False
        self.video_writer = None

    def update_pid(self, error, state):
        if abs(error) < 10: return 0  
        state["int"] = max(-30, min(30, state["int"] + error * 0.02))
        der = (error - state["prev"]) / 0.02
        state["prev"] = error
        return (state["p"] * error) + (state["i"] * state["int"]) + (state["d"] * der)

    def draw_hud(self, frame, tracking):
        color = (0, 255, 0) if tracking else (0, 0, 255)
        cv2.line(frame, (WIDTH//2 - 20, HEIGHT//2), (WIDTH//2 + 20, HEIGHT//2), color, 2)
        cv2.line(frame, (WIDTH//2, HEIGHT//2 - 20), (WIDTH//2, HEIGHT//2 + 20), color, 2)
        
        cv2.putText(frame, f"PAN: {self.pan:.1f} TILT: {self.tilt:.1f}", (20, HEIGHT-20), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
        if self.is_recording:
            cv2.putText(frame, "REC", (20, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

def main():
    cap = cv2.VideoCapture(0)
    pt = ProTracker()
    tracking = False

    while True:
        ret, frame = cap.read()
        if not ret: break
        frame = cv2.flip(frame, 1)
        display = frame.copy()

        if tracking:
            success, box = pt.tracker.update(frame)
            if success:
                x, y, w, h = [int(v) for v in box]
                err_x = (x + w//2) - WIDTH//2
                err_y = (y + h//2) - HEIGHT//2
                
                pt.error_history.append(err_x / 5)
                if len(pt.error_history) > 60: pt.error_history.pop(0)
                
                pt.pan = max(0, min(180, pt.pan - pt.update_pid(err_x, pt.pid_x) * 0.08))
                pt.tilt = max(0, min(180, pt.tilt + pt.update_pid(err_y, pt.pid_y) * 0.08))
                
                cv2.rectangle(display, (x, y), (x+w, y+h), (0, 255, 0), 2)
            else:
                tracking = False
                print("[LOG] Втрачено")
        else:
            pt.pan += (90 - pt.pan) * 0.05
            pt.tilt += (90 - pt.tilt) * 0.05

        rw, rh = int(WIDTH / ZOOM_FACTOR), int(HEIGHT / ZOOM_FACTOR)
        
        vx = int(WIDTH/2 + (pt.pan-90)*(WIDTH/180))
        vy = int(HEIGHT/2 + (pt.tilt-90)*(HEIGHT/180))
        
        x1 = max(0, min(WIDTH - rw, vx - rw // 2))
        y1 = max(0, min(HEIGHT - rh, vy - rh // 2))
        
        crop = frame[y1:y1+rh, x1:x1+rw]
        zoom_view = cv2.resize(crop, (WIDTH, HEIGHT))
        
        pt.draw_hud(zoom_view, tracking)
        
        if pt.is_recording and pt.video_writer:
            pt.video_writer.write(zoom_view)

        cv2.imshow("Original Scene", display)
        cv2.imshow("PTZ Output (Zoomed)", zoom_view)

        key = cv2.waitKey(1) & 0xFF
        if key == ord('s'):
            bbox = cv2.selectROI("Original Scene", display, False)
            if bbox[2] > 0:
                pt.tracker = cv2.TrackerCSRT_create()
                pt.tracker.init(frame, bbox)
                tracking = True
        elif key == ord('v'):
            if not pt.is_recording:
                pt.video_writer = cv2.VideoWriter('tracking_demo.avi', 
                                  cv2.VideoWriter_fourcc(*'XVID'), 20.0, (WIDTH, HEIGHT))
                pt.is_recording = True
                print("[LOG] Запис пішов")
            else:
                pt.is_recording = False
                pt.video_writer.release()
                print("[LOG] Відео збережено")
        elif key == ord('q'): break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()