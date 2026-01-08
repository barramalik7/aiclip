"""
AI Viral Clipper - Smart Cropper Service
Handles intelligent video reframing using face tracking and fallback logic.
"""
import shutil
from pathlib import Path
from typing import Optional


from shared import logger
from infrastructure.media.processors import media_processor
from infrastructure.media.trackers import create_tracker

# Optional CV2 support
try:
    import cv2
    HAS_CV2 = True
except ImportError:
    HAS_CV2 = False
    logger.warning("CV2 not found. Smart cropping will fallback to center.")


class SmartCropper:
    """Service for intelligent video cropping."""

    def __init__(self, tracker_type: str = "kalman"):
        """
        Initialize cropper.
        
        Args:
            tracker_type: Type of tracker to use ('kalman', 'simple', etc.)
        """
        self.tracker_type = tracker_type

    def crop_clip(self, input_path: str, output_path: str) -> None:
        """
        Crop a single clip to 9:16 vertical format.
        Uses face tracking if available, otherwise center crop.
        
        Args:
            input_path: Path to source clip
            output_path: Path to save cropped clip (usually temp filename)
        """
        path_in = Path(input_path)
        path_out = Path(output_path)
        
        if not path_in.exists():
            logger.warning(f"Clip not found for cropping: {input_path}")
            return

        # 1. Determine Crop Center
        center_x = self._detect_face_center(str(path_in))
        
        # 2. Perform Crop
        media_processor.crop_to_vertical(
            str(path_in), 
            str(path_out), 
            center_x=center_x
        )
        
        # 3. Commit Change (Overwrite original if temp is successful)
        # The engine logic was: temp -> move to input.
        # We will follow that pattern here to ensure the file at input_path
        # becomes the cropped version, or we can just return the output path.
        # Looking at original engine.py: it moves temp_output to input_path.
        # Let's keep the signature simple: input -> output. 
        # But to match the engine's behavior "Modify in place" roughly:
        
        if path_out.exists():
            shutil.move(str(path_out), str(path_in))
            logger.info(f"Successfully reframed to 9:16: {path_in.name}")

    def _detect_face_center(self, video_path: str) -> Optional[int]:
        """
        Detect face center in the middle frame of the video.
        Returns X coordinate or None.
        """
        if not HAS_CV2:
            return None

        tracker = None
        center_x = None
        
        try:
            tracker = create_tracker(self.tracker_type)
            cap = cv2.VideoCapture(video_path)
            
            if cap.isOpened():
                # Read middle frame
                frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
                cap.set(cv2.CAP_PROP_POS_FRAMES, frame_count // 2)
                ret, frame = cap.read()
                
                if ret:
                    face = tracker.detect_face(frame)
                    if face:
                        center_x = face.center_x
                        logger.info(f"Detected face at x={center_x}")
                    else:
                        logger.debug("No face detected, using center crop")
            
            cap.release()
            
        except Exception as e:
            logger.warning(f"Face detection failed: {e}")
        finally:
            if tracker:
                tracker.close()
                
        return center_x
