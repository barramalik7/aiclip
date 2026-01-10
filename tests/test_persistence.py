"""Quick test for persistence layer."""
import sys
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from db.database import init_database
from db.repository import VideoRepository, ClipRepository
from db.database import database
from core.models import Video, ViralClip

# Initialize
init_database()

# Use unique ID
test_id = f"test_{datetime.now().strftime('%H%M%S')}"

# Test Video CRUD
with database.session() as session:
    repo = VideoRepository(session)
    
    # Create
    video = Video(
        id=test_id,
        url=f"https://youtube.com/watch?v={test_id}",
        title="Test Video",
        channel="Test Channel",
        duration=120
    )
    created = repo.create(video)
    print(f"[OK] Created video: {created.id}")
    
    # Read
    found = repo.get_by_id(test_id)
    print(f"[OK] Found video: {found.title}")
    
    # Count
    count = repo.count()
    print(f"[OK] Total videos: {count}")

# Test Clip CRUD
with database.session() as session:
    clip_repo = ClipRepository(session)
    
    clip = ViralClip(
        video_id=test_id,
        start_time=10.0,
        end_time=45.0,
        viral_score=92,
        hook_description="Strong opener",
        trigger_reason="Controversial take",
        transcript="This is a test transcript..."
    )
    created_clip = clip_repo.create(clip)
    print(f"[OK] Created clip: {created_clip.id} with score {created_clip.viral_score}")
    
    # Get by video
    clips = clip_repo.get_by_video(test_id)
    print(f"[OK] Clips for video: {len(clips)}")

# Clean up
with database.session() as session:
    clip_repo = ClipRepository(session)
    video_repo = VideoRepository(session)
    clip_repo.delete_by_video(test_id)
    video_repo.delete(test_id)
    print("[OK] Cleanup complete")

print("\n=== All persistence tests passed! ===")
