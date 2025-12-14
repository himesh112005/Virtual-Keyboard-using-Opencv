import cv2
from cvzone.HandTrackingModule import HandDetector
import numpy as np
import cvzone
from pynput.keyboard import Controller
import time

# Initialize Camera
cap = cv2.VideoCapture(0)
cap.set(3, 1280)
cap.set(4, 720)

# Initialize Hand Detector
detector = HandDetector(detectionCon=0.8, maxHands=1)

# Keyboard Layout
keys = [["Q", "W", "E", "R", "T", "Y", "U", "I", "O", "P"],
        ["A", "S", "D", "F", "G", "H", "J", "K", "L", ";"],
        ["Z", "X", "C", "V", "B", "N", "M", ",", ".", "/"],
        ["SPACE", "BACKSPACE", "CLEAR"]] 

finalText = ""
keyboard = Controller()

# State Variables
isClicked = False
clickStartTime = 0
cooldownTime = 0.25 
pTime = 0

# Colors (BGR)
KEY_COLOR = (255, 0, 255)         # Purple/Neon
KEY_HOVER_COLOR = (0, 255, 0)     # Green
KEY_CLICK_COLOR = (0, 0, 255)     # Red
TEXT_COLOR = (255, 255, 255)      # White
TEXT_FIELD_COLOR = (50, 50, 50)   # Dark Gray
BORDER_COLOR = (255, 255, 255)    # White

class Button():
    def __init__(self, pos, text, size=[85, 85]):
        self.pos = pos
        self.text = text
        self.size = size
        
        # Adjust size for special keys
        if text == "SPACE":
            self.size = [300, 85]
        elif text in ["BACKSPACE", "CLEAR"]:
            self.size = [200, 85]

def drawAll(img, buttonList):
    # Create a transparent overlay
    overlay = img.copy()
    
    # Draw the keyboard background
    cv2.rectangle(overlay, (25, 25), (1255, 455), (0, 0, 0), cv2.FILLED)
    
    for button in buttonList:
        x, y = button.pos
        w, h = button.size
        
        # Draw key background
        cv2.rectangle(overlay, (x, y), (x + w, y + h), KEY_COLOR, cv2.FILLED)
        
        # Draw key border
        cvzone.cornerRect(overlay, (x, y, w, h), 20, rt=0, colorC=BORDER_COLOR)
        
        # Draw text
        font_scale = 2 if len(button.text) > 1 else 4
        text_thickness = 2 if len(button.text) > 1 else 4
        
        # Center text calculation
        text_size = cv2.getTextSize(button.text, cv2.FONT_HERSHEY_PLAIN, font_scale, text_thickness)[0]
        text_x = x + (w - text_size[0]) // 2
        text_y = y + (h + text_size[1]) // 2
        
        cv2.putText(overlay, button.text, (text_x, text_y),
                    cv2.FONT_HERSHEY_PLAIN, font_scale, TEXT_COLOR, text_thickness)

    # Apply transparency
    alpha = 0.4
    img = cv2.addWeighted(overlay, alpha, img, 1 - alpha, 0)
    return img

# Create Button Objects
buttonList = []
for i in range(len(keys)):
    for j, key in enumerate(keys[i]):
        if key == "SPACE":
            pos_x = 390
            pos_y = 100 * i + 50
        elif key == "BACKSPACE":
            pos_x = 700
            pos_y = 100 * i + 50
        elif key == "CLEAR":
            pos_x = 910
            pos_y = 100 * i + 50
        else:
            pos_x = 100 * j + 50
            pos_y = 100 * i + 50

        buttonList.append(Button([pos_x, pos_y], key))

while True:
    success, img = cap.read()
    if not success:
        break
        
    img = cv2.flip(img, 1)
    hands, img = detector.findHands(img, flipType=False)
    
    # Draw Keyboard
    img = drawAll(img, buttonList)
    
    if hands:
        lmList = hands[0]['lmList']
        index_finger = lmList[8]
        middle_finger = lmList[12]
        
        for button in buttonList:
            x, y = button.pos
            w, h = button.size
            
            # Check if index finger is over the button
            if x < index_finger[0] < x + w and y < index_finger[1] < y + h:
                
                # Hover Effect
                cv2.rectangle(img, (x - 5, y - 5), (x + w + 5, y + h + 5), KEY_HOVER_COLOR, cv2.FILLED)
                cv2.putText(img, button.text, (x + 20, y + 65),
                            cv2.FONT_HERSHEY_PLAIN, 4, (255, 255, 255), 4)
                
                # Calculate distance between index and middle finger
                l, _, _ = detector.findDistance((index_finger[0], index_finger[1]), 
                                              (middle_finger[0], middle_finger[1]), img)
                
                # Click Condition
                if l < 40:
                    current_time = time.time()
                    if (current_time - clickStartTime) > cooldownTime:
                        # Click Effect
                        cv2.rectangle(img, (x, y), (x + w, y + h), KEY_CLICK_COLOR, cv2.FILLED)
                        cv2.putText(img, button.text, (x + 20, y + 65),
                                    cv2.FONT_HERSHEY_PLAIN, 4, (255, 255, 255), 4)
                        
                        # Handle Key Press
                        if button.text == "SPACE":
                            finalText += " "
                            keyboard.press(" ")
                            keyboard.release(" ")
                        elif button.text == "BACKSPACE":
                            if finalText:
                                finalText = finalText[:-1]
                                keyboard.press('\b')
                                keyboard.release('\b')
                        elif button.text == "CLEAR":
                            finalText = ""
                        else:
                            finalText += button.text
                            keyboard.press(button.text)
                            keyboard.release(button.text)
                        
                        clickStartTime = current_time
                        
                        # Visual Feedback for Click
                        cv2.circle(img, (index_finger[0], index_finger[1]), 20, (0, 255, 0), cv2.FILLED)

    # Draw Text Field
    cv2.rectangle(img, (50, 550), (1230, 650), TEXT_FIELD_COLOR, cv2.FILLED)
    cv2.rectangle(img, (50, 550), (1230, 650), BORDER_COLOR, 3)
    
    # Display Text (Scroll if too long)
    if len(finalText) > 30:
        displayed_text = finalText[-30:]
    else:
        displayed_text = finalText
        
    cv2.putText(img, displayed_text, (60, 625),
                cv2.FONT_HERSHEY_PLAIN, 4, TEXT_COLOR, 4)
    
    # FPS Calculation
    cTime = time.time()
    fps = 1 / (cTime - pTime + 0.001)
    pTime = cTime
    
    # Display FPS and Title
    cv2.putText(img, f'FPS: {int(fps)}', (1100, 50), cv2.FONT_HERSHEY_PLAIN, 2, (255, 255, 255), 2)
    cv2.putText(img, "AI Virtual Keyboard", (50, 50), cv2.FONT_HERSHEY_COMPLEX, 1, (255, 255, 255), 2)
    
    cv2.imshow("Virtual Keyboard", img)
    
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()