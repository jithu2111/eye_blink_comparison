import cv2
import mediapipe as mp
import numpy as np
from scipy.spatial import distance as dist


class BlinkDetector:
    """Detects eye blinks using facial landmarks and Eye Aspect Ratio (EAR)"""

    def __init__(self, ear_threshold=0.25, consec_frames=2):
        """
        Initialize the blink detector

        Args:
            ear_threshold: Eye Aspect Ratio threshold for blink detection
            consec_frames: Number of consecutive frames eye must be closed to count as blink
        """
        self.EAR_THRESHOLD = ear_threshold
        self.CONSEC_FRAMES = consec_frames

        # Initialize MediaPipe Face Mesh
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )

        # Eye landmark indices for MediaPipe Face Mesh
        # Left eye: [33, 160, 158, 133, 153, 144]
        # Right eye: [362, 385, 387, 263, 373, 380]
        self.LEFT_EYE = [33, 160, 158, 133, 153, 144]
        self.RIGHT_EYE = [362, 385, 387, 263, 373, 380]

        # Blink tracking variables
        self.frame_counter = 0
        self.total_blinks = 0

    def eye_aspect_ratio(self, eye_landmarks):
        """
        Calculate Eye Aspect Ratio (EAR)

        EAR = (||p2-p6|| + ||p3-p5||) / (2 * ||p1-p4||)

        Args:
            eye_landmarks: Array of 6 (x,y) coordinates for eye landmarks

        Returns:
            float: Eye aspect ratio
        """
        # Compute euclidean distances between vertical eye landmarks
        A = dist.euclidean(eye_landmarks[1], eye_landmarks[5])
        B = dist.euclidean(eye_landmarks[2], eye_landmarks[4])

        # Compute euclidean distance between horizontal eye landmarks
        C = dist.euclidean(eye_landmarks[0], eye_landmarks[3])

        # Calculate EAR
        ear = (A + B) / (2.0 * C)
        return ear

    def get_eye_landmarks(self, landmarks, image_shape, eye_indices):
        """
        Extract eye landmarks from face mesh

        Args:
            landmarks: MediaPipe face landmarks
            image_shape: Shape of the image (height, width, channels)
            eye_indices: Indices of eye landmarks to extract

        Returns:
            numpy array: Array of (x, y) coordinates
        """
        h, w = image_shape[:2]
        eye_points = []

        for idx in eye_indices:
            landmark = landmarks[idx]
            x = int(landmark.x * w)
            y = int(landmark.y * h)
            eye_points.append([x, y])

        return np.array(eye_points)

    def detect_blink(self, frame):
        """
        Detect blinks in a frame

        Args:
            frame: BGR image frame

        Returns:
            tuple: (processed_frame, current_blink_count, ear_value)
        """
        # Convert to RGB for MediaPipe
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.face_mesh.process(rgb_frame)

        ear = 0.0
        blink_detected = False

        if results.multi_face_landmarks:
            face_landmarks = results.multi_face_landmarks[0]

            # Get eye landmarks
            left_eye = self.get_eye_landmarks(
                face_landmarks.landmark,
                frame.shape,
                self.LEFT_EYE
            )
            right_eye = self.get_eye_landmarks(
                face_landmarks.landmark,
                frame.shape,
                self.RIGHT_EYE
            )

            # Calculate EAR for both eyes
            left_ear = self.eye_aspect_ratio(left_eye)
            right_ear = self.eye_aspect_ratio(right_eye)

            # Average EAR for both eyes
            ear = (left_ear + right_ear) / 2.0

            # Check if EAR is below threshold (eye is closed)
            if ear < self.EAR_THRESHOLD:
                self.frame_counter += 1
            else:
                # If eyes were closed for sufficient frames, count as blink
                if self.frame_counter >= self.CONSEC_FRAMES:
                    self.total_blinks += 1
                    blink_detected = True
                self.frame_counter = 0

            # Draw eye landmarks for visualization
            for point in left_eye:
                cv2.circle(frame, tuple(point), 2, (0, 255, 0), -1)
            for point in right_eye:
                cv2.circle(frame, tuple(point), 2, (0, 255, 0), -1)

        return frame, self.total_blinks, ear, blink_detected

    def reset(self):
        """Reset blink counters"""
        self.frame_counter = 0
        self.total_blinks = 0

    def release(self):
        """Release resources"""
        self.face_mesh.close()