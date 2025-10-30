import cv2
import mediapipe as mp
import time
import math
import ctypes
import pyautogui 

# Initialize MediaPipe Hands
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(static_image_mode=False, max_num_hands=2, min_detection_confidence=0.1, min_tracking_confidence=0.5)
mp_drawing = mp.solutions.drawing_utils

def display_text(frame, text, position=(50, 50), font=cv2.FONT_HERSHEY_SIMPLEX, font_scale=1, color=(0, 255, 0), thickness=2):
    cv2.putText(frame, text, position, font, font_scale, color, thickness)


# Function to increase volume
def increase_volume(frame):
    # Increase volume by sending keyboard events
    for _ in range(1):  # Increase volume gradually (you can adjust the number of iterations)
        ctypes.windll.user32.keybd_event(0xAF, 0, 0, 0)  # Key code for volume up
        ctypes.windll.user32.keybd_event(0xAF, 0, 2, 0)  # Key release
    display_text(frame, "Volume Increasing", (50, 50))
# Function to decrease volume
def decrease_volume(frame):
    # Decrease volume by sending keyboard events
    for _ in range(1):  # Decrease volume gradually (you can adjust the number of iterations)
        ctypes.windll.user32.keybd_event(0xAE, 0, 0, 0)  # Key code for volume down
        ctypes.windll.user32.keybd_event(0xAE, 0, 2, 0)  # Key release
    display_text(frame, "Volume Decreasing", (50, 50))

# Function to adjust volume based on hand gesture
def adjust_volume(gesture, frame):
    if gesture == 'up':
        pyautogui.press('volumeup', presses=volume_increment)
        display_text(frame, "Volume Increased")
    elif gesture == 'down':
        pyautogui.press('volumedown', presses=volume_decrement)
        display_text(frame, "Volume Decreased")
      

 # Function to pause the song
def pause_song(frame):
    # Pause song by sending keyboard events
    ctypes.windll.user32.keybd_event(0xB3, 0, 0, 0)  # Key code for media play/pause
    ctypes.windll.user32.keybd_event(0xB3, 0, 2, 0)  # Key release
    display_text(frame, "Song Paused", (50, frame.shape[0]-50))

# Function to play the song
def play_song(frame):
    # Play song by sending keyboard events
    ctypes.windll.user32.keybd_event(0xB3, 0, 0, 0)  # Key code for media play/pause
    ctypes.windll.user32.keybd_event(0xB3, 0, 2, 0)  # Key release
    display_text(frame, "Song Played", (50, frame.shape[0]-50))

# Function to play the next song
def next_song(frame):
    pyautogui.press('nexttrack')
    display_text(frame, "Next Song Played", (50, frame.shape[0]-50))


# Function to play the previous song
def previous_song(frame):
    pyautogui.press('prevtrack')
    display_text(frame, "Previous Song Played", (50, frame.shape[0]-50))
    

# Initialize variables
pTime = 0
cap = cv2.VideoCapture(0)

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        continue

    # Convert the image to RGB
    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    # Process the image with MediaPipe Hands
    results = hands.process(frame_rgb)
    
    if results.multi_hand_landmarks:
        # Iterate through each detected hand
        for hand_landmarks in results.multi_hand_landmarks:
            # Display lines around the hand
            mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            # Extract landmarks
            landmarks = [[lmk.x, lmk.y, lmk.z] for lmk in hand_landmarks.landmark]
            

            # Calculate distances
            thumb_tip = landmarks[4]
            index_tip = landmarks[8]
            middle_tip = landmarks[12]
            ring_tip = landmarks[16]
            pinky_tip = landmarks[20]

            
            thumb_index_dist = math.sqrt((thumb_tip[0] - index_tip[0])**2 + (thumb_tip[1] - index_tip[1])**2 + (thumb_tip[2] - index_tip[2])**2)
            thumb_middle_dist = math.sqrt((thumb_tip[0] - middle_tip[0])**2 + (thumb_tip[1] - middle_tip[1])**2 + (thumb_tip[2] - middle_tip[2])**2)
            thumb_ring_dist = math.sqrt((thumb_tip[0] - ring_tip[0])**2 + (thumb_tip[1] - ring_tip[1])**2 + (thumb_tip[2] - ring_tip[2])**2)
            thumb_pinky_dist = math.sqrt((thumb_tip[0] - pinky_tip[0])**2 + (thumb_tip[1] - pinky_tip[1])**2 + (thumb_tip[2] - pinky_tip[2])**2)

            # Check if thumb is close to other fingers for volume control
            if thumb_index_dist < 0.05 or thumb_middle_dist < 0.05 or thumb_ring_dist < 0.05 or thumb_pinky_dist < 0.05:
                decrease_volume(frame)
            else:
                increase_volume(frame)


            if thumb_index_dist < 0.05 and thumb_middle_dist < 0.05:
                pause_song(frame)
            elif thumb_index_dist < 0.05 and thumb_ring_dist < 0.05:
                play_song(frame)
            elif thumb_index_dist < 0.05 and thumb_pinky_dist < 0.05:
                next_song(frame)
            elif thumb_middle_dist < 0.05 and thumb_pinky_dist < 0.05:
                previous_song(frame)    
                
    #if not hand_detected:
     #   display_text(frame, "No Hand Gesture Detected")
                
    # Display the frame
    cv2.imshow('Hand Gesture Volume and Playback Control', frame)

    # Exit loop if 'esc' is pressed
    if cv2.waitKey(5) & 0xFF == 27:
        break

# Release resources
cap.release()
cv2.destroyAllWindows()
