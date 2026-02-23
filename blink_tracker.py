import cv2
import time
import json
from datetime import datetime
from blink_detector import BlinkDetector


class BlinkRateTracker:
    """Tracks and analyzes blink rates over time"""

    def __init__(self):
        """Initialize blink rate tracker"""
        self.detector = BlinkDetector()
        self.results = {}

    def calculate_blink_rate(self, total_blinks, actual_duration):
        """
        Calculate blink rate statistics

        Args:
            total_blinks: Total number of blinks detected
            actual_duration: Actual duration in seconds

        Returns:
            dict: Statistics including blinks per minute and per second
        """
        blinks_per_second = total_blinks / actual_duration if actual_duration > 0 else 0
        blinks_per_minute = blinks_per_second * 60

        return {
            'blinks_per_second': round(blinks_per_second, 3),
            'blinks_per_minute': round(blinks_per_minute, 2)
        }

    def run_tracking_session(self, scenario_name, video_path):
        """
        Run a blink tracking session from a video file

        Args:
            scenario_name: Name of the scenario (e.g., "movie" or "reading")
            video_path: Path to the video file

        Returns:
            dict: Results of the tracking session
        """
        print(f"\n{'='*60}")
        print(f"BLINK RATE TRACKING - {scenario_name.upper()} SCENARIO")
        print(f"{'='*60}")
        print(f"Video: {video_path}")
        print(f"\nProcessing video...")

        cap = cv2.VideoCapture(video_path)

        if not cap.isOpened():
            print(f"Error: Could not open video file: {video_path}")
            return None

        # Get video properties
        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        video_duration = total_frames / fps if fps > 0 else 0

        print(f"Video FPS: {fps:.2f}")
        print(f"Total Frames: {total_frames}")
        print(f"Video Duration: {video_duration:.2f} seconds")

        # Start tracking
        self.detector.reset()
        self.results['start_time'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.results['scenario'] = scenario_name
        self.results['video_path'] = video_path
        self.results['video_fps'] = round(fps, 2)
        self.results['video_duration'] = round(video_duration, 2)

        frame_count = 0
        start_time = time.time()

        while True:
            ret, frame = cap.read()
            if not ret:
                break

            frame_count += 1
            elapsed_time = frame_count / fps if fps > 0 else 0

            # Detect blinks
            processed_frame, total_blinks, ear, blink_detected = self.detector.detect_blink(frame)

            # Calculate current blink rate
            current_stats = self.calculate_blink_rate(total_blinks, elapsed_time)

            # Display information on frame
            cv2.putText(processed_frame, f"Scenario: {scenario_name}", (20, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            cv2.putText(processed_frame, f"Time: {int(elapsed_time)}s / {int(video_duration)}s", (20, 60),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
            cv2.putText(processed_frame, f"Blinks: {total_blinks}", (20, 90),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            cv2.putText(processed_frame, f"Blinks/min: {current_stats['blinks_per_minute']:.2f}",
                       (20, 120), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            cv2.putText(processed_frame, f"EAR: {ear:.3f}", (20, 150),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 0, 255), 2)

            if blink_detected:
                cv2.putText(processed_frame, "BLINK!", (20, 180),
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 3)

            # Progress bar
            bar_width = 400
            bar_height = 20
            progress = min(1.0, elapsed_time / video_duration) if video_duration > 0 else 0
            cv2.rectangle(processed_frame, (20, 200), (20 + bar_width, 200 + bar_height),
                         (255, 255, 255), 2)
            cv2.rectangle(processed_frame, (20, 200),
                         (20 + int(bar_width * progress), 200 + bar_height),
                         (0, 255, 0), -1)

            cv2.imshow('Blink Rate Tracker', processed_frame)

            # Allow user to quit early
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                print("\nProcessing interrupted by user")
                break

            # Show progress every 30 frames
            if frame_count % 30 == 0:
                print(f"Progress: {int(progress * 100)}% - Frame {frame_count}/{total_frames} - Blinks: {total_blinks}")

        # Calculate final results
        processing_time = time.time() - start_time
        actual_duration = frame_count / fps if fps > 0 else 0

        self.results['end_time'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.results['total_blinks'] = self.detector.total_blinks
        self.results['frames_processed'] = frame_count
        self.results['actual_duration_seconds'] = round(actual_duration, 2)
        self.results['processing_time_seconds'] = round(processing_time, 2)

        stats = self.calculate_blink_rate(self.results['total_blinks'], actual_duration)
        self.results['blinks_per_second'] = stats['blinks_per_second']
        self.results['blinks_per_minute'] = stats['blinks_per_minute']

        # Cleanup
        cap.release()
        cv2.destroyAllWindows()
        self.detector.release()

        print(f"\n✓ Processing complete!")
        print(f"Frames processed: {frame_count}/{total_frames}")
        print(f"Processing time: {processing_time:.2f} seconds")

        return self.results

    def save_results(self, filename):
        """Save results to JSON file"""
        with open(filename, 'w') as f:
            json.dump(self.results, f, indent=4)
        print(f"Results saved to: {filename}")