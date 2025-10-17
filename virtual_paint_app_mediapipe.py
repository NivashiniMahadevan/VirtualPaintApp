import cv2
import numpy as np
import time
import mediapipe as mp

class VirtualPaintApp:
    def __init__(self):
        """Initialize the Virtual Paint App with webcam and MediaPipe hand detection."""
        # Initialize webcam
        self.cap = cv2.VideoCapture(0)
        self.cap.set(3, 1280)  # Width
        self.cap.set(4, 720)   # Height
        
        # Initialize MediaPipe hands
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.8,
            min_tracking_confidence=0.5
        )
        self.mp_drawing = mp.solutions.drawing_utils
        
        # Drawing parameters
        self.drawColor = (0, 255, 0)  # Default color (BGR format)
        self.brushThickness = 15
        self.eraserThickness = 50
        
        # Previous finger tip position for drawing lines
        self.xp, self.yp = 0, 0
        
        # Canvas for drawing (transparent overlay)
        self.canvas = np.zeros((720, 1280, 3), np.uint8)
        
        # Color palette setup
        self.colors = [
            (0, 0, 255),    # Red (BGR)
            (0, 255, 0),    # Green (BGR)
            (255, 0, 0),    # Blue (BGR)
            (0, 255, 255),  # Yellow (BGR)
            (255, 0, 255),  # Magenta (BGR)
            (255, 255, 255) # White (BGR) - Eraser
        ]
        
        self.colorNames = ["Red", "Green", "Blue", "Yellow", "Magenta", "Eraser"]
        
        # UI elements dimensions
        self.colorBoxSize = 80
        self.colorBoxSpacing = 10
        self.paletteY = 50
        self.clearButtonSize = 100
        
        # Clear button hover detection
        self.clearButtonHoverStart = None
        self.clearButtonHoverDuration = 1.0  # seconds
    
    def draw_color_palette(self, img):
        """Draw the color palette at the top of the screen."""
        # Draw background for palette
        cv2.rectangle(img, (0, 0), (len(self.colors) * (self.colorBoxSize + self.colorBoxSpacing), 
                     self.paletteY + self.colorBoxSize), (50, 50, 50), -1)
        
        # Draw color boxes
        for i, color in enumerate(self.colors):
            x = i * (self.colorBoxSize + self.colorBoxSpacing) + self.colorBoxSpacing
            y = self.paletteY
            
            # Draw color box
            cv2.rectangle(img, (x, y), (x + self.colorBoxSize, y + self.colorBoxSize), color, -1)
            
            # Add border
            borderColor = (255, 255, 255) if color == self.drawColor else (100, 100, 100)
            cv2.rectangle(img, (x, y), (x + self.colorBoxSize, y + self.colorBoxSize), borderColor, 2)
            
            # Add color name
            cv2.putText(img, self.colorNames[i], (x + 5, y + self.colorBoxSize - 5), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
    
    def draw_clear_button(self, img):
        """Draw the Clear All button at the top-right corner."""
        x = img.shape[1] - self.clearButtonSize - 20
        y = 20
        
        # Draw button background
        buttonColor = (0, 100, 200) if self.clearButtonHoverStart else (0, 50, 100)
        cv2.rectangle(img, (x, y), (x + self.clearButtonSize, y + self.clearButtonSize), buttonColor, -1)
        
        # Draw button border
        cv2.rectangle(img, (x, y), (x + self.clearButtonSize, y + self.clearButtonSize), (255, 255, 255), 2)
        
        # Add "Clear All" text
        textSize = cv2.getTextSize("Clear All", cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)[0]
        textX = x + (self.clearButtonSize - textSize[0]) // 2
        textY = y + (self.clearButtonSize + textSize[1]) // 2
        cv2.putText(img, "Clear All", (textX, textY), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        return x, y
    
    def check_color_selection(self, x, y):
        """Check if finger is hovering over a color box and update selected color."""
        for i, color in enumerate(self.colors):
            colorX = i * (self.colorBoxSize + self.colorBoxSpacing) + self.colorBoxSpacing
            colorY = self.paletteY
            
            if colorX <= x <= colorX + self.colorBoxSize and colorY <= y <= colorY + self.colorBoxSize:
                self.drawColor = color
                return True
        return False
    
    def check_clear_button_hover(self, x, y, buttonX, buttonY):
        """Check if finger is hovering over the clear button."""
        if buttonX <= x <= buttonX + self.clearButtonSize and buttonY <= y <= buttonY + self.clearButtonSize:
            if self.clearButtonHoverStart is None:
                self.clearButtonHoverStart = time.time()
            elif time.time() - self.clearButtonHoverStart >= self.clearButtonHoverDuration:
                # Clear the canvas
                self.canvas = np.zeros((720, 1280, 3), np.uint8)
                self.clearButtonHoverStart = None
                return True
        else:
            self.clearButtonHoverStart = None
        return False
    
    def draw_on_canvas(self, x, y):
        """Draw a line on the canvas from previous position to current position."""
        if self.xp == 0 and self.yp == 0:
            self.xp, self.yp = x, y
        
        # Use different thickness for eraser
        thickness = self.eraserThickness if self.drawColor == (255, 255, 255) else self.brushThickness
        
        cv2.line(self.canvas, (self.xp, self.yp), (x, y), self.drawColor, thickness)
        self.xp, self.yp = x, y
    
    def get_finger_position(self, hand_landmarks, img_shape):
        """Extract index finger tip position from MediaPipe hand landmarks."""
        # Get index finger tip (landmark 8)
        h, w, c = img_shape
        x = int(hand_landmarks.landmark[8].x * w)
        y = int(hand_landmarks.landmark[8].y * h)
        return x, y
    
    def is_index_finger_up(self, hand_landmarks):
        """Check if index finger is pointing up (simplified version)."""
        # Get index finger landmarks
        index_tip = hand_landmarks.landmark[8]
        index_pip = hand_landmarks.landmark[6]
        index_mcp = hand_landmarks.landmark[5]
        
        # Simple check: index finger tip is above PIP joint
        # This is more lenient and easier to trigger
        return index_tip.y < index_pip.y
    
    def run(self):
        """Main application loop."""
        print("Virtual Paint App Started!")
        print("Instructions:")
        print("- Use your index finger to draw")
        print("- Hover over color boxes to change colors")
        print("- Hover over 'Clear All' button for 1 second to clear canvas")
        print("- Press 'Q' to quit")
        
        while True:
            # Read webcam frame
            success, img = self.cap.read()
            if not success:
                print("Failed to read from webcam")
                break
            
            # Flip image horizontally for mirror effect
            img = cv2.flip(img, 1)
            
            # Convert BGR to RGB for MediaPipe (only when needed)
            img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            
            # Process hand detection
            results = self.hands.process(img_rgb)
            
            # Draw UI elements
            self.draw_color_palette(img)
            clearButtonX, clearButtonY = self.draw_clear_button(img)
            
            if results.multi_hand_landmarks:
                for hand_landmarks in results.multi_hand_landmarks:
                    # Draw hand landmarks (for debugging)
                    self.mp_drawing.draw_landmarks(img, hand_landmarks, self.mp_hands.HAND_CONNECTIONS)
                    
                    # Get index finger tip coordinates
                    x1, y1 = self.get_finger_position(hand_landmarks, img.shape)
                    
                    # Check for color selection
                    self.check_color_selection(x1, y1)
                    
                    # Check for clear button hover
                    self.check_clear_button_hover(x1, y1, clearButtonX, clearButtonY)
                    
                    # Check if index finger is up (for drawing)
                    finger_up = self.is_index_finger_up(hand_landmarks)
                    
                    if finger_up:
                        # Make sure we're not in the color palette area
                        if y1 > self.paletteY + self.colorBoxSize + 20:
                            self.draw_on_canvas(x1, y1)
                        # Draw finger tip circle in drawing color
                        cv2.circle(img, (x1, y1), 15, self.drawColor, cv2.FILLED)
                        # Add text indicator
                        cv2.putText(img, "DRAWING", (x1+20, y1), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
                    else:
                        # Reset previous position when not drawing
                        self.xp, self.yp = 0, 0
                        # Draw finger tip circle in red when not drawing
                        cv2.circle(img, (x1, y1), 15, (0, 0, 255), cv2.FILLED)
                        # Add text indicator
                        cv2.putText(img, "NOT DRAWING", (x1+20, y1), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)
            
            # Merge canvas with webcam feed using cv2.addWeighted
            # Create a mask from the canvas (where there's drawing)
            canvas_gray = cv2.cvtColor(self.canvas, cv2.COLOR_BGR2GRAY)
            _, mask = cv2.threshold(canvas_gray, 1, 255, cv2.THRESH_BINARY)
            mask_inv = cv2.bitwise_not(mask)
            
            # Remove drawing area from original image
            img_bg = cv2.bitwise_and(img, img, mask=mask_inv)
            
            # Add the drawing canvas
            img_fg = cv2.bitwise_and(self.canvas, self.canvas, mask=mask)
            
            # Combine background and foreground
            img = cv2.add(img_bg, img_fg)
            
            # Display instructions
            cv2.putText(img, "Virtual Paint App - Press 'Q' to quit", (10, img.shape[0] - 20), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            # Show the image
            cv2.imshow("Virtual Paint App", img)
            
            # Check for quit
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        # Cleanup
        self.cap.release()
        cv2.destroyAllWindows()
        print("Virtual Paint App closed.")

if __name__ == "__main__":
    app = VirtualPaintApp()
    app.run()
