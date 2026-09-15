import cv2
import mediapipe as mp
import win32gui
import win32con
import ctypes
import time
# import pyautogui
# import pydirectinput

# ******************
# Controller Style 1
# ******************
camera_video = cv2.VideoCapture(0) # opens the webcam

game_type = 3 # GAME TYPE 0: TM Electronic Sports World Cup
              # GAME TYPE 1: TM Nations Forever
              # GAME TYPE 2: TM United Forever
              # GAME TYPE 3: TM 2020

mpHands = mp.solutions.hands # access hand tracking solution

# ---- FASTER MODEL CONFIG ----
hands = mpHands.Hands(
    static_image_mode=False,
    max_num_hands=2,
    model_complexity=0,            # use the fastest model
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

mpDraw = mp.solutions.drawing_utils # drawing stuff

landmarks_1 = [(-1, -1)] * 21
landmarks_2 = [(-1, -1)] * 21

VK_ACCELERATE   = 0xC8 # 'ARROW_UP'
VK_BRAKE        = 0xD0 # 'ARROW_DOWN'
VK_STEER_LEFT   = 0xCB # 'ARROW_LEFT'
VK_STEER_RIGHT  = 0xCD # 'ARROW_RIGHT'
VK_GIVE_UP      = 0xD3 # 'DELETE'
VK_RESPAWN      = 0x9D # 'RIGHT CONTROL'
VK_ACTION_KEY_1 = 0x02 # '1'
VK_ACTION_KEY_2 = 0x03 # '2'
VK_ACTION_KEY_3 = 0x04 # '3'
VK_ACTION_KEY_4 = 0x05 # '4'
VK_ACTION_KEY_5 = 0x06 # '5'

p_input_accelerate = False
p_input_brake = False
p_input_steer_left = False
p_input_steer_right = False

c_input_accelerate = False
c_input_brake = False
c_input_steer_left = False
c_input_steer_right = False

input_give_up = False
input_respawn = False

held_steer_angle = 0
held_action_key = 0

color_accelerate = (0, 255, 255)
color_brake = (0, 255, 255)
color_steer_left = (0, 255, 255)
color_steer_right = (0, 255, 255)

p_time = 0
c_time = 0
restart_counter = 0
restart_threshold = 35

SendInput = ctypes.windll.user32.SendInput
PUL = ctypes.POINTER(ctypes.c_ulong)

class KeyBdInput(ctypes.Structure):
    """This class was sourced from: https://stackoverflow.com/questions/14489013/simulate-python-keypresses-for-controlling-a-game."""
    _fields_ = [("wVk", ctypes.c_ushort),
                ("wScan", ctypes.c_ushort),
                ("dwFlags", ctypes.c_ulong),
                ("time", ctypes.c_ulong),
                ("dwExtraInfo", PUL)]

class HardwareInput(ctypes.Structure):
    """This class was sourced from: https://stackoverflow.com/questions/14489013/simulate-python-keypresses-for-controlling-a-game."""
    _fields_ = [("uMsg", ctypes.c_ulong),
                ("wParamL", ctypes.c_short),
                ("wParamH", ctypes.c_ushort)]

class MouseInput(ctypes.Structure):
    """This class was sourced from: https://stackoverflow.com/questions/14489013/simulate-python-keypresses-for-controlling-a-game."""
    _fields_ = [("dx", ctypes.c_long),
                ("dy", ctypes.c_long),
                ("mouseData", ctypes.c_ulong),
                ("dwFlags", ctypes.c_ulong),
                ("time",ctypes.c_ulong),
                ("dwExtraInfo", PUL)]

class InputI(ctypes.Union):
    """This class was sourced from: https://stackoverflow.com/questions/14489013/simulate-python-keypresses-for-controlling-a-game."""
    _fields_ = [("ki", KeyBdInput),
                 ("mi", MouseInput),
                 ("hi", HardwareInput)]

class Input(ctypes.Structure):
    """This class was sourced from: https://stackoverflow.com/questions/14489013/simulate-python-keypresses-for-controlling-a-game."""
    _fields_ = [("type", ctypes.c_ulong),
                ("ii", InputI)]

class WindowNotFoundError(Exception):
    """This class was sourced from: https://stackoverflow.com/questions/14489013/simulate-python-keypresses-for-controlling-a-game."""
    pass

def bring_window_to_top(window_name):

    def window_dict_handler(hwnd, top_windows):
        top_windows[hwnd] = win32gui.GetWindowText(hwnd)

    tw, expt = {}, True
    win32gui.EnumWindows(window_dict_handler, tw)
    for handle in tw:
        if tw[handle] == window_name:
            win32gui.ShowWindow(handle, win32con.SW_NORMAL)
            #win32gui.BringWindowToTop(handle)
            win32gui.SetForegroundWindow(handle)
            expt = False
    if expt:
        raise WindowNotFoundError(f"'{window_name}' does not appear to be a window.")

def detect_pose():
    global c_input_accelerate
    global c_input_brake
    global c_input_steer_left
    global c_input_steer_right
    global input_give_up
    global input_respawn
    global held_steer_angle

    multiplier = 35
    no_steer_threshold = 10

    if abs(landmarks_1[4][0] - landmarks_2[4][0]) > 35 and abs(landmarks_1[8][0] - landmarks_2[8][0]) < 25 and abs(landmarks_1[8][1] - landmarks_2[8][1]) < 5:
        input_give_up = True
    elif abs(landmarks_1[4][0] - landmarks_2[4][0]) < 25 and abs(landmarks_1[4][1] - landmarks_2[4][1]) < 5:
        input_respawn = True

    if (abs(landmarks_1[0][1] - landmarks_1[9][1])) != 0 and (abs(landmarks_1[0][1] - landmarks_1[12][1])) != 0 and (abs(landmarks_2[0][1] - landmarks_2[12][1])) != 0:
        held_steer_angle = int((abs(landmarks_1[0][1] - landmarks_2[0][1])) / (abs(landmarks_1[0][1] - landmarks_1[9][1])) * multiplier)
        if held_steer_angle > 100:
            held_steer_angle = 100
        if (abs(landmarks_1[0][0] - landmarks_1[1][0])) / (abs(landmarks_1[0][1] - landmarks_1[12][1])) < 0.4 and \
                (abs(landmarks_2[0][0] - landmarks_2[1][0])) / (abs(landmarks_2[0][1] - landmarks_2[12][1])) < 0.4:
            if held_steer_angle > no_steer_threshold and landmarks_1[0][0] < landmarks_1[1][0] and landmarks_1[0][1] < landmarks_2[0][1]:
                c_input_accelerate = True
                c_input_steer_right = True
            elif held_steer_angle > no_steer_threshold and landmarks_1[0][0] < landmarks_1[1][0] and landmarks_1[0][1] >= landmarks_2[0][1]:
                c_input_accelerate = True
                c_input_steer_left = True
            elif held_steer_angle > no_steer_threshold and landmarks_1[0][0] > landmarks_1[1][0] and landmarks_1[0][1] < landmarks_2[0][1]:
                c_input_accelerate = True
                c_input_steer_left = True
            elif held_steer_angle > no_steer_threshold and landmarks_1[0][0] > landmarks_1[1][0] and landmarks_1[0][1] >= landmarks_2[0][1]:
                c_input_accelerate = True
                c_input_steer_right = True
            else:
                c_input_accelerate = True

        elif (abs(landmarks_1[0][0] - landmarks_1[1][0])) / (abs(landmarks_1[0][1] - landmarks_1[12][1])) >= 0.4 and \
                (abs(landmarks_2[0][0] - landmarks_2[1][0])) / (abs(landmarks_2[0][1] - landmarks_2[12][1])) >= 0.4:
            if held_steer_angle > no_steer_threshold and landmarks_1[0][0] < landmarks_1[1][0] and landmarks_1[0][1] < landmarks_2[0][1]:
                c_input_brake = True
                c_input_steer_right = True
            elif held_steer_angle > no_steer_threshold and landmarks_1[0][0] < landmarks_1[1][0] and landmarks_1[0][1] >= landmarks_2[0][1]:
                c_input_brake = True
                c_input_steer_left = True
            elif held_steer_angle > no_steer_threshold and landmarks_1[0][0] > landmarks_1[1][0] and landmarks_1[0][1] < landmarks_2[0][1]:
                c_input_brake = True
                c_input_steer_left = True
            elif held_steer_angle > no_steer_threshold and landmarks_1[0][0] > landmarks_1[1][0] and landmarks_1[0][1] >= landmarks_2[0][1]:
                c_input_brake = True
                c_input_steer_right = True
            else:
                c_input_brake = True
        else:
            if held_steer_angle > no_steer_threshold and landmarks_1[0][0] - landmarks_1[1][0] < 0:
                c_input_steer_left = True
            elif held_steer_angle > no_steer_threshold and landmarks_1[0][0] - landmarks_1[1][0] >= 0:
                c_input_steer_right = True
            else:
                print("No input detected, somehow.")

def PressKey(hexKeyCode):
    """This function was sourced from: https://stackoverflow.com/questions/14489013/simulate-python-keypresses-for-controlling-a-game."""
    extra = ctypes.c_ulong(0)
    ii_ = InputI()
    ii_.ki = KeyBdInput( 0, hexKeyCode, 0x0008, 0, ctypes.pointer(extra) )
    x = Input( ctypes.c_ulong(1), ii_ )
    ctypes.windll.user32.SendInput(1, ctypes.pointer(x), ctypes.sizeof(x))

def ReleaseKey(hexKeyCode):
    """This function was sourced from: https://stackoverflow.com/questions/14489013/simulate-python-keypresses-for-controlling-a-game."""
    extra = ctypes.c_ulong(0)
    ii_ = InputI()
    ii_.ki = KeyBdInput( 0, hexKeyCode, 0x0008 | 0x0002, 0, ctypes.pointer(extra) )
    x = Input( ctypes.c_ulong(1), ii_ )
    ctypes.windll.user32.SendInput(1, ctypes.pointer(x), ctypes.sizeof(x))

if game_type == 0:
    #bring_window_to_top("TmNationsESWC")
    print("MESSAGE: Controls for this game were not implemented in time.")
elif game_type == 1:
    #bring_window_to_top("TmForever")
    print("MESSAGE: Controls for this game were not implemented in time.")
elif game_type == 2:
    #bring_window_to_top("TrackMania United Forever")
    print("MESSAGE: Controls for this game were not implemented in time.")
elif game_type == 3:
    bring_window_to_top("Trackmania")
    VK_RESPAWN = 0x0E  # 'BACKSPACE'
else:
    print("MESSAGE: Please select a valid game type.")


def send_key_presses():
    global p_input_accelerate
    global p_input_brake
    global p_input_steer_left
    global p_input_steer_right
    global c_input_accelerate
    global c_input_brake
    global c_input_steer_left
    global c_input_steer_right
    global input_give_up
    global input_respawn
    global held_steer_angle
    global held_action_key

    global color_accelerate
    global color_brake
    global color_steer_left
    global color_steer_right

    global restart_counter

    if p_input_accelerate == False and c_input_accelerate == True:
        PressKey(VK_ACCELERATE)
        color_accelerate = (255, 0, 0)
    elif p_input_accelerate == True and c_input_accelerate == False:
        ReleaseKey(VK_ACCELERATE)
        color_accelerate = (0, 255, 255)

    if p_input_brake == False and c_input_brake == True:
        PressKey(VK_BRAKE)
        color_brake = (255, 0, 0)
    elif p_input_brake == True and c_input_brake == False:
        ReleaseKey(VK_BRAKE)
        color_brake = (0, 255, 255)

    if held_steer_angle <= 28:
        if held_action_key != VK_ACTION_KEY_1:
            ReleaseKey(held_action_key)
            PressKey(VK_ACTION_KEY_1)
            held_action_key = VK_ACTION_KEY_1
    elif held_steer_angle <= 46:
        if held_action_key != VK_ACTION_KEY_2:
            ReleaseKey(held_action_key)
            PressKey(VK_ACTION_KEY_2)
            held_action_key = VK_ACTION_KEY_2
    elif held_steer_angle <= 64:
        if held_action_key != VK_ACTION_KEY_3:
            ReleaseKey(held_action_key)
            PressKey(VK_ACTION_KEY_3)
            held_action_key = VK_ACTION_KEY_3
    elif held_steer_angle <= 82:
        if held_action_key != VK_ACTION_KEY_4:
            ReleaseKey(held_action_key)
            PressKey(VK_ACTION_KEY_4)
            held_action_key = VK_ACTION_KEY_4
    elif held_steer_angle <= 100:
        if held_action_key != VK_ACTION_KEY_5:
            ReleaseKey(held_action_key)
            PressKey(VK_ACTION_KEY_5)
            held_action_key = VK_ACTION_KEY_5

    if p_input_steer_left == False and c_input_steer_left == True:
        PressKey(VK_STEER_LEFT)
        color_steer_left = (255, 0, 0)
    elif p_input_steer_left == True and c_input_steer_left == False:
        ReleaseKey(VK_STEER_LEFT)
        color_steer_left = (0, 255, 255)

    if p_input_steer_right == False and c_input_steer_right == True:
        PressKey(VK_STEER_RIGHT)
        color_steer_right = (255, 0, 0)
    elif p_input_steer_right == True and c_input_steer_right == False:
        ReleaseKey(VK_STEER_RIGHT)
        color_steer_right = (0, 255, 255)

    if input_give_up:
        PressKey(VK_GIVE_UP)

        ReleaseKey(VK_ACCELERATE)
        ReleaseKey(VK_BRAKE)
        ReleaseKey(VK_STEER_LEFT)
        ReleaseKey(VK_STEER_RIGHT)
        ReleaseKey(VK_ACTION_KEY_1)
        ReleaseKey(VK_ACTION_KEY_2)
        ReleaseKey(VK_ACTION_KEY_3)
        ReleaseKey(VK_ACTION_KEY_4)
        ReleaseKey(VK_ACTION_KEY_5)
        ReleaseKey(VK_GIVE_UP)
        ReleaseKey(VK_RESPAWN)

        held_steer_angle = 0
        held_action_key = 0
        restart_counter = 0
        p_input_accelerate = False
        p_input_brake = False
        p_input_steer_left = False
        p_input_steer_right = False
    elif input_respawn:
        PressKey(VK_RESPAWN)

        ReleaseKey(VK_ACCELERATE)
        ReleaseKey(VK_BRAKE)
        ReleaseKey(VK_STEER_LEFT)
        ReleaseKey(VK_STEER_RIGHT)
        ReleaseKey(VK_ACTION_KEY_1)
        ReleaseKey(VK_ACTION_KEY_2)
        ReleaseKey(VK_ACTION_KEY_3)
        ReleaseKey(VK_ACTION_KEY_4)
        ReleaseKey(VK_ACTION_KEY_5)
        ReleaseKey(VK_GIVE_UP)
        ReleaseKey(VK_RESPAWN)

        held_steer_angle = 0
        held_action_key = 0
        restart_counter = 0
        p_input_accelerate = False
        p_input_brake = False
        p_input_steer_left = False
        p_input_steer_right = False
    else:
        p_input_accelerate = c_input_accelerate
        p_input_brake = c_input_brake
        p_input_steer_left = c_input_steer_left
        p_input_steer_right = c_input_steer_right

    c_input_accelerate = False
    c_input_brake = False
    c_input_steer_left = False
    c_input_steer_right = False
    input_give_up = False
    input_respawn = False

# ==========================
# HIGH-FPS MAIN LOOP CHANGES
# ==========================

# Optional: lower camera resolution (helps FPS)
camera_video.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
camera_video.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

frame_idx = 0
last_results = None

while camera_video.isOpened():
    #print("Counter: ", restart_counter)
    success, img = camera_video.read() # captures each frame from webcam
    if not success:
        break

    img = cv2.flip(img, 1) # flips image horizontally - just good for real time interaction
    frame_idx += 1

    # ---- process on a smaller frame for speed ----
    small = cv2.resize(img, (320, 240))
    imgRGB_small = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)

    # ---- run MediaPipe only every 2nd frame ----
    if frame_idx % 2 == 0 or last_results is None:
        results = hands.process(imgRGB_small)
        last_results = results
    else:
        results = last_results

    if results and results.multi_hand_landmarks: # if the hands are detected, process the landmarks
        hand_count = 0

        for handLms in results.multi_hand_landmarks: # contains all the landmarks - gets x,y coord and convert to pixelized values
            h, w, c = img.shape
            for id, lm in enumerate(handLms.landmark):
                cx, cy = int(lm.x * w), int(lm.y * h)
                if hand_count == 0:
                    landmarks_1[id] = (cx, cy)
                elif hand_count == 1:
                    landmarks_2[id] = (cx, cy)

            # NOTE: you can comment this out for a bit more FPS
            mpDraw.draw_landmarks(img, handLms, mpHands.HAND_CONNECTIONS)

            hand_count = hand_count + 1
            if hand_count >= 2:
                break

        if len(results.multi_hand_landmarks) == 2 and restart_counter > restart_threshold:
            detect_pose()
            send_key_presses()
    else:
        ReleaseKey(VK_ACCELERATE)
        ReleaseKey(VK_BRAKE)
        ReleaseKey(VK_STEER_LEFT)
        ReleaseKey(VK_STEER_RIGHT)
        ReleaseKey(VK_ACTION_KEY_1)
        ReleaseKey(VK_ACTION_KEY_2)
        ReleaseKey(VK_ACTION_KEY_3)
        ReleaseKey(VK_ACTION_KEY_4)
        ReleaseKey(VK_ACTION_KEY_5)
        ReleaseKey(VK_GIVE_UP)
        ReleaseKey(VK_RESPAWN)

        held_steer_angle = 0
        held_action_key = 0
        p_input_accelerate = False
        p_input_brake = False
        p_input_steer_left = False
        p_input_steer_right = False

    # Check for FPS and update window
    c_time = time.time()
    fps = 1 / (c_time - p_time) if p_time != 0 else 0
    p_time = c_time
    restart_counter += 1

    cv2.putText(img, str(int(fps)), (10, 45), cv2.FONT_HERSHEY_PLAIN, 3,
                (10, 10, 155), 3)
    cv2.putText(img, "W", (450, 45), cv2.FONT_HERSHEY_PLAIN, 3,
                color_accelerate, 3)
    cv2.putText(img, "S", (500, 45), cv2.FONT_HERSHEY_PLAIN, 3,
                color_brake, 3)
    cv2.putText(img, "A", (550, 45), cv2.FONT_HERSHEY_PLAIN, 3,
                color_steer_left, 3)
    cv2.putText(img, "D", (600, 45), cv2.FONT_HERSHEY_PLAIN, 3,
                color_steer_right, 3)
    cv2.rectangle(img, (475, 60), (625, 87), (0, 255, 255), -1)

    if held_steer_angle == 0:
        cv2.rectangle(img, (478, 63), (int(622 - ((622 - 478) * (1 - (held_steer_angle / 100)))), 84), (0, 255, 255), -1)
    else:
        cv2.rectangle(img, (478, 63), (int(622 - ((622 - 478) * (1 - (held_steer_angle / 100)))), 84), (255, 0, 0), -1)
    cv2.putText(img, str(int(held_steer_angle)), (480, 81), cv2.FONT_HERSHEY_PLAIN, 1.5, (0, 255, 255), 2)

    cv2.imshow("User Camera", img)
    key = cv2.waitKey(1) & 0xFF
    if key == 27: # escape key pressed
        break

# ============================================
# Release VideoCapture object and close window
# ============================================
camera_video.release()
cv2.destroyAllWindows()