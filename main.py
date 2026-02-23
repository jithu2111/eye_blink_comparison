#!/usr/bin/env python3
"""
Eye Blink Rate Detection - Main Application
Analyzes blink rates for both movie watching and document reading scenarios
and compares the results
"""

import sys
import os
import json
from blink_tracker import BlinkRateTracker


def print_header(title):
    """Print a formatted header"""
    print("\n" + "="*70)
    print(title.center(70))
    print("="*70)


def get_video_path(scenario_name):
    """
    Get video path from user input

    Args:
        scenario_name: Name of the scenario (e.g., "Movie" or "Reading")

    Returns:
        str: Path to the video file
    """
    while True:
        print(f"\n{scenario_name} Scenario:")
        video_path = input(f"Enter path to {scenario_name.lower()} video: ").strip()

        if os.path.exists(video_path):
            return video_path
        else:
            print(f"Error: File not found: {video_path}")
            retry = input("Try again? (y/n): ").strip().lower()
            if retry != 'y':
                return None


def compare_scenarios(movie_results, reading_results):
    """
    Compare and display results from both scenarios

    Args:
        movie_results: Results from movie watching scenario
        reading_results: Results from document reading scenario
    """
    print_header("COMPARISON RESULTS")

    print("\n" + "-"*70)
    print("MOVIE WATCHING SCENARIO".center(70))
    print("-"*70)
    print(f"Video: {movie_results['video_path']}")
    print(f"Duration: {movie_results['video_duration']:.2f} seconds")
    print(f"Total Blinks: {movie_results['total_blinks']}")
    print(f"Blinks per Second: {movie_results['blinks_per_second']:.3f}")
    print(f"Blinks per Minute: {movie_results['blinks_per_minute']:.2f}")

    print("\n" + "-"*70)
    print("DOCUMENT READING SCENARIO".center(70))
    print("-"*70)
    print(f"Video: {reading_results['video_path']}")
    print(f"Duration: {reading_results['video_duration']:.2f} seconds")
    print(f"Total Blinks: {reading_results['total_blinks']}")
    print(f"Blinks per Second: {reading_results['blinks_per_second']:.3f}")
    print(f"Blinks per Minute: {reading_results['blinks_per_minute']:.2f}")

    print("\n" + "="*70)
    print("ANALYSIS".center(70))
    print("="*70)

    # Calculate differences
    blink_diff_per_sec = reading_results['blinks_per_second'] - movie_results['blinks_per_second']
    blink_diff_per_min = reading_results['blinks_per_minute'] - movie_results['blinks_per_minute']
    total_diff = reading_results['total_blinks'] - movie_results['total_blinks']

    # Percentage change
    if movie_results['blinks_per_minute'] > 0:
        percent_change = (blink_diff_per_min / movie_results['blinks_per_minute']) * 100
    else:
        percent_change = 0

    print(f"\nDifference in Total Blinks:")
    print(f"  Reading - Movie = {total_diff:+d} blinks")

    print(f"\nDifference in Blink Rate (per second):")
    print(f"  Reading - Movie = {blink_diff_per_sec:+.3f} blinks/sec")

    print(f"\nDifference in Blink Rate (per minute):")
    print(f"  Reading - Movie = {blink_diff_per_min:+.2f} blinks/min")
    print(f"  Percentage Change: {percent_change:+.1f}%")

    # Interpretation
    print("\n" + "-"*70)
    print("INTERPRETATION".center(70))
    print("-"*70)

    if abs(blink_diff_per_min) < 2:
        conclusion = "Similar blink rates in both scenarios"
        explanation = "The blink rates are roughly the same in both activities."
    elif blink_diff_per_min > 0:
        conclusion = "Higher blink rate while READING"
        explanation = "You blink more frequently when reading documents."
    else:
        conclusion = "Higher blink rate while WATCHING MOVIES"
        explanation = "You blink more frequently when watching movies."

    print(f"\nConclusion: {conclusion}")
    print(f"{explanation}")

    # Scientific context
    print("\n" + "-"*70)
    print("SCIENTIFIC CONTEXT".center(70))
    print("-"*70)
    print("\nNormal blink rate: 15-20 blinks per minute (average)")
    print("\nResearch findings:")
    print("  - Reading typically REDUCES blink rate (concentration)")
    print("  - Screen viewing often REDUCES blink rate (digital eye strain)")
    print("  - Movie watching may vary based on engagement level")

    print("\nYour Results:")
    print(f"  Movie watching: {movie_results['blinks_per_minute']:.2f} blinks/min", end="")
    if movie_results['blinks_per_minute'] < 15:
        print(" (Below average)")
    elif movie_results['blinks_per_minute'] > 20:
        print(" (Above average)")
    else:
        print(" (Normal range)")

    print(f"  Reading: {reading_results['blinks_per_minute']:.2f} blinks/min", end="")
    if reading_results['blinks_per_minute'] < 15:
        print(" (Below average)")
    elif reading_results['blinks_per_minute'] > 20:
        print(" (Above average)")
    else:
        print(" (Normal range)")

    # Health recommendations
    print("\n" + "-"*70)
    print("RECOMMENDATIONS".center(70))
    print("-"*70)

    if movie_results['blinks_per_minute'] < 10 or reading_results['blinks_per_minute'] < 10:
        print("\n⚠ Your blink rate is below normal in one or both scenarios!")
        print("\nConsider:")
        print("  - Taking regular breaks (20-20-20 rule)")
        print("  - Adjusting screen brightness")
        print("  - Using artificial tears if eyes feel dry")
        print("  - Ensuring proper lighting")
    else:
        print("\n✓ Your blink rates appear to be in a healthy range")
        print("Continue practicing good eye health habits!")

    # Save comparison
    comparison = {
        'movie': movie_results,
        'reading': reading_results,
        'comparison': {
            'difference_total_blinks': total_diff,
            'difference_per_second': round(blink_diff_per_sec, 3),
            'difference_per_minute': round(blink_diff_per_min, 2),
            'percent_change': round(percent_change, 1),
            'conclusion': conclusion
        }
    }

    with open('blink_rate_comparison.json', 'w') as f:
        json.dump(comparison, f, indent=4)

    print("\n" + "="*70)
    print("Results saved to: blink_rate_comparison.json")
    print("="*70 + "\n")


def main():
    """Main application entry point"""
    print_header("EYE BLINK RATE DETECTION APPLICATION")

    print("\nThis application analyzes and compares blink rates between")
    print("two scenarios: movie watching and document reading.")
    print("\nYou will need:")
    print("  1. A video of someone watching a movie")
    print("  2. A video of someone reading a document")

    # Check for command line arguments
    if len(sys.argv) == 3:
        movie_video = sys.argv[1]
        reading_video = sys.argv[2]

        if not os.path.exists(movie_video):
            print(f"\nError: Movie video not found: {movie_video}")
            return
        if not os.path.exists(reading_video):
            print(f"\nError: Reading video not found: {reading_video}")
            return
    else:
        print("\nUsage: python main.py <movie_video> <reading_video>")
        print("Example: python main.py videos/movie.mp4 videos/reading.mp4")
        print("\nOr enter paths interactively below:")

        # Get video paths interactively
        movie_video = get_video_path("Movie Watching")
        if not movie_video:
            print("\nMovie video required. Exiting.")
            return

        reading_video = get_video_path("Document Reading")
        if not reading_video:
            print("\nReading video required. Exiting.")
            return

    print_header("PROCESSING VIDEOS")

    # Process movie watching video
    print("\n[1/2] Processing Movie Watching Video...")
    movie_tracker = BlinkRateTracker()
    movie_results = movie_tracker.run_tracking_session(
        scenario_name="Movie",
        video_path=movie_video
    )

    if not movie_results:
        print("\nError: Failed to process movie video")
        return

    movie_tracker.save_results('movie_blink_results.json')

    # Process document reading video
    print("\n[2/2] Processing Document Reading Video...")
    reading_tracker = BlinkRateTracker()
    reading_results = reading_tracker.run_tracking_session(
        scenario_name="Reading",
        video_path=reading_video
    )

    if not reading_results:
        print("\nError: Failed to process reading video")
        return

    reading_tracker.save_results('reading_blink_results.json')

    # Compare and display results
    compare_scenarios(movie_results, reading_results)


if __name__ == "__main__":
    main()