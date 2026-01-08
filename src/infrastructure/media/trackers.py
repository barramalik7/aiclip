"""
AI Viral Clipper - Face Tracker with Kalman Smoothing
Smooth camera movement for 9:16 crops without jitter.
"""
import numpy as np
from dataclasses import dataclass
from typing import List, Tuple, Optional

from shared import logger


@dataclass
class FacePosition:
    """Detected face position in a frame."""
    frame_num: int
    center_x: int
    center_y: int
    width: int
    height: int
    confidence: float = 1.0


class KalmanSmoother:
    """
    1D Kalman filter for smoothing face X positions.
    Prevents jittery camera movement in 9:16 crops.
    """
    
    def __init__(
        self,
        process_noise: float = 0.01,
        measurement_noise: float = 0.1,
        initial_estimate: float = 0.5
    ):
        """
        Initialize Kalman filter.
        
        Args:
            process_noise: How much the true position can change between frames
            measurement_noise: How noisy the measurements are
            initial_estimate: Starting estimate (0-1 normalized position)
        """
        self.process_noise = process_noise
        self.measurement_noise = measurement_noise
        
        # State
        self.estimate = initial_estimate
        self.error_estimate = 1.0
    
    def update(self, measurement: float) -> float:
        """
        Update filter with new measurement and return smoothed value.
        
        Args:
            measurement: New observed position (0-1 normalized)
            
        Returns:
            Smoothed position
        """
        # Prediction step
        prediction = self.estimate
        prediction_error = self.error_estimate + self.process_noise
        
        # Update step
        kalman_gain = prediction_error / (prediction_error + self.measurement_noise)
        self.estimate = prediction + kalman_gain * (measurement - prediction)
        self.error_estimate = (1 - kalman_gain) * prediction_error
        
        return self.estimate
    
    def reset(self, initial_estimate: float = 0.5) -> None:
        """Reset filter state."""
        self.estimate = initial_estimate
        self.error_estimate = 1.0


class RollingAverageSmoother:
    """Simple rolling average for position smoothing."""
    
    def __init__(self, window_size: int = 15):
        self.window_size = window_size
        self.history: List[float] = []
    
    def update(self, value: float) -> float:
        """Add value and return smoothed average."""
        self.history.append(value)
        if len(self.history) > self.window_size:
            self.history.pop(0)
        return sum(self.history) / len(self.history)
    
    def reset(self) -> None:
        """Clear history."""
        self.history.clear()


class FaceTracker:
    """
    Track faces across video frames with smoothed positioning.
    
    Uses MediaPipe for detection (when available) with Kalman smoothing
    to create smooth "camera glide" effect for 9:16 crops.
    """
    
    def __init__(self, smoothing_type: str = "kalman"):
        """
        Initialize tracker.
        
        Args:
            smoothing_type: "kalman" or "rolling" for different smoothing algorithms
        """
        self.smoothing_type = smoothing_type
        
        if smoothing_type == "kalman":
            self.smoother = KalmanSmoother(
                process_noise=0.005,
                measurement_noise=0.05
            )
        else:
            self.smoother = RollingAverageSmoother(window_size=10)
        
        self._mp_face_detection = None
        self._init_mediapipe()
    
    def _init_mediapipe(self) -> None:
        """Initialize MediaPipe face detection if available."""
        try:
            import mediapipe as mp
            # Handle different mediapipe packaging structures
            mp_solutions = None
            if hasattr(mp, "solutions"):
                mp_solutions = mp.solutions
            else:
                try:
                    import mediapipe.python.solutions as mp_sol
                    mp_solutions = mp_sol
                except ImportError:
                    logger.warning("MediaPipe legacy 'solutions' not found.")

            if mp_solutions and hasattr(mp_solutions, "face_detection"):
                self._mp_face_detection = mp_solutions.face_detection.FaceDetection(
                    model_selection=1,  # Full range model
                    min_detection_confidence=0.5
                )
                logger.info("MediaPipe face detection initialized")
            else:
                # Try V2 Tasks API if V1 Solutions is not available
                logger.info("Attempting to initialize MediaPipe V2 Tasks API...")
                from mediapipe.tasks import python as mp_python
                from mediapipe.tasks.python import vision
                
                # Note: This requires a model file (.tflite), which we might not have.
                # If we don't have it, we'll still fallback to center.
                self._mp_face_detection = None
                logger.warning("MediaPipe legacy API missing. Falling back to center crop.")
                
        except Exception as e:
            logger.warning(f"MediaPipe initialization failed: {e}")
            self._mp_face_detection = None
    
    def detect_face(self, frame: np.ndarray) -> Optional[FacePosition]:
        """
        Detect primary face in frame.
        
        Args:
            frame: BGR image as numpy array
            
        Returns:
            FacePosition or None if no face detected
        """
        if self._mp_face_detection is None:
            return None
        
        import cv2
        
        # Convert BGR to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self._mp_face_detection.process(rgb_frame)
        
        if not results.detections:
            return None
        
        # Get the most confident detection
        detection = max(results.detections, key=lambda d: d.score[0])
        bbox = detection.location_data.relative_bounding_box
        
        h, w = frame.shape[:2]
        
        return FacePosition(
            frame_num=0,  # Set by caller
            center_x=int((bbox.xmin + bbox.width / 2) * w),
            center_y=int((bbox.ymin + bbox.height / 2) * h),
            width=int(bbox.width * w),
            height=int(bbox.height * h),
            confidence=detection.score[0]
        )
    
    def get_smoothed_crop_x(
        self,
        face_x: int,
        frame_width: int,
        crop_width: int
    ) -> int:
        """
        Get smoothed X position for cropping.
        
        Args:
            face_x: Detected face center X
            frame_width: Original frame width
            crop_width: Target crop width (for 9:16)
            
        Returns:
            Smoothed X offset for crop
        """
        # Normalize face position to 0-1
        normalized = face_x / frame_width
        
        # Apply smoothing
        smoothed = self.smoother.update(normalized)
        
        # Convert back to pixel coordinates
        smoothed_x = int(smoothed * frame_width)
        
        # Calculate crop offset (centered on face)
        crop_x = smoothed_x - crop_width // 2
        
        # Clamp to valid range
        crop_x = max(0, min(crop_x, frame_width - crop_width))
        
        return crop_x
    
    def process_video_frames(
        self,
        frames: List[np.ndarray],
        crop_width: int
    ) -> List[int]:
        """
        Process all frames and return smoothed crop X positions.
        
        Args:
            frames: List of video frames
            crop_width: Target crop width
            
        Returns:
            List of X offsets for each frame
        """
        if not frames:
            return []
        
        frame_height, frame_width = frames[0].shape[:2]
        crop_positions = []
        
        self.smoother.reset()
        
        for i, frame in enumerate(frames):
            face = self.detect_face(frame)
            
            if face:
                crop_x = self.get_smoothed_crop_x(
                    face.center_x,
                    frame_width,
                    crop_width
                )
            else:
                # No face - use center or last known position
                crop_x = (frame_width - crop_width) // 2
            
            crop_positions.append(crop_x)
            
            if i % 100 == 0:
                logger.debug(f"Processed frame {i}/{len(frames)}")
        
        return crop_positions
    
    def close(self) -> None:
        """Release resources."""
        if self._mp_face_detection:
            self._mp_face_detection.close()


# Factory function
def create_tracker(smoothing_type: str = "kalman") -> FaceTracker:
    """Create a face tracker with specified smoothing."""
    return FaceTracker(smoothing_type=smoothing_type)
