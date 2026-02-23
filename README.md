# Eye Blink Rate Detection Application

A computer vision application that analyzes and compares eye blink rates between two scenarios: watching a movie and reading a document.

---

## Table of Contents
- [Overview](#overview)
- [Features](#features)
- [Requirements](#requirements)
- [Installation](#installation)
- [How to Run](#how-to-run)
- [Concepts Used](#concepts-used)
- [Project Structure](#project-structure)
- [Output](#output)

---

## Overview

This application uses computer vision and facial landmark detection to automatically count eye blinks in videos. It processes two videos (one of someone watching a movie, another of someone reading a document) and compares the blink rates to determine which activity results in more blinking.

**Research Question:** Do people blink more while watching movies or reading documents?

---

## Features

- **Automated blink detection** using facial landmarks and Eye Aspect Ratio (EAR)
- **Dual scenario analysis** (movie watching vs. document reading)
- **Real-time visualization** showing detected blinks as videos process
- **Detailed statistics** including blinks per second and blinks per minute
- **Comparative analysis** with scientific context and health recommendations
- **JSON export** of all results for further analysis

---

## Requirements

- **Python 3.7 or higher**
- **Video files:** Two videos showing your face while performing different activities
  - Video 1: You watching a movie (recommended: 1 minute)
  - Video 2: You reading a document (recommended: 1 minute)
- **Good video quality:**
  - Face clearly visible
  - Good lighting (no backlighting)
  - Stable camera position
  - Camera at eye level

---

## Installation

### Step 1: Clone or Download the Project

Download all project files to a directory on your computer.

### Step 2: Install Dependencies

Open a terminal/command prompt in the project directory and run:

```bash
pip install -r requirements.txt
```

This will install:
- `opencv-python` - Computer vision library for video processing
- `mediapipe` - Google's ML framework for facial landmark detection
- `numpy` - Numerical computing library
- `scipy` - Scientific computing library for distance calculations

### Step 3: Prepare Your Videos

Record two videos:

1. **Movie Watching Video:**
   - Record yourself watching a movie/video
   - Keep your face visible to the camera
   - Duration: ~1 minute (or any length)
   - Try to blink naturally

2. **Document Reading Video:**
   - Record yourself reading a document (physical or digital)
   - Keep your face visible to the camera
   - Duration: ~1 minute (or any length)
   - Try to blink naturally

**Tips for good videos:**
- Ensure adequate lighting on your face
- Position camera directly in front of you
- Keep your face in frame throughout
- Avoid rapid head movements

---

## How to Run

### Method 1: Command Line (Recommended)

Run the application with both video paths as arguments:

```bash
python main.py path/to/movie_video.mp4 path/to/reading_video.mp4
```

**Example:**
```bash
python main.py videos/watching_movie.mp4 videos/reading_document.mp4
```

### Method 2: Interactive Mode

Run the application without arguments:

```bash
python main.py
```

The program will prompt you to enter the paths to both videos.

### What Happens When You Run It:

1. **Processing Movie Video:**
   - Opens the movie watching video
   - Detects face and eye landmarks in each frame
   - Counts blinks throughout the video
   - Shows real-time visualization with progress bar
   - Saves results to `movie_blink_results.json`

2. **Processing Reading Video:**
   - Opens the document reading video
   - Detects face and eye landmarks in each frame
   - Counts blinks throughout the video
   - Shows real-time visualization with progress bar
   - Saves results to `reading_blink_results.json`

3. **Comparison & Analysis:**
   - Displays results from both scenarios side-by-side
   - Calculates differences in blink rates
   - Provides interpretation of findings
   - Compares to normal blink rates (15-20 blinks/min)
   - Gives health recommendations
   - Saves comparison to `blink_rate_comparison.json`

### Controls During Execution:

- **Press 'q'** - Quit processing current video early
- The video window shows:
  - Green dots on eyes (landmarks)
  - Current blink count
  - Blinks per minute
  - EAR (Eye Aspect Ratio) value
  - Progress bar
  - "BLINK!" indicator when blink detected

---

## Concepts Used

### 1. Facial Landmark Detection

**Technology:** MediaPipe Face Mesh

MediaPipe is a machine learning framework developed by Google that can detect 468 3D facial landmarks in real-time. This application uses it to locate specific points around the eyes.

**How it works:**
- Each frame of the video is processed by the Face Mesh model
- The model identifies 468 facial landmarks
- We extract 12 specific landmarks (6 per eye) for blink detection

**Eye Landmarks Used:**
- **Left Eye:** Landmarks [33, 160, 158, 133, 153, 144]
- **Right Eye:** Landmarks [362, 385, 387, 263, 373, 380]

### 2. Eye Aspect Ratio (EAR)

**Concept:** Mathematical formula to determine if eyes are open or closed

The Eye Aspect Ratio algorithm was developed by Soukupová and Čech (2016) for real-time blink detection.

**Formula:**
```
EAR = (||p2-p6|| + ||p3-p5||) / (2 * ||p1-p4||)
```

Where:
- `p1-p6` are the 6 landmark points around one eye
- `||p2-p6||` and `||p3-p5||` are vertical distances
- `||p1-p4||` is the horizontal distance
- `||` denotes Euclidean distance

**Why it works:**
- When eyes are open: EAR is roughly constant (~0.3)
- When eyes close: EAR drops significantly (~0.1-0.2)
- The ratio normalizes for different face sizes and distances

**Visualization:**
```
       p2
       |
p1 --- * --- p4    (Eye open: EAR ≈ 0.3)
       |
       p3

p1 --------- p4    (Eye closed: EAR ≈ 0.1)
```

### 3. Blink Detection Algorithm

**Threshold-based Detection:**

The application uses two key parameters:

1. **EAR Threshold:** 0.25
   - If EAR < 0.25, eye is considered closed
   - If EAR ≥ 0.25, eye is considered open

2. **Consecutive Frames:** 2
   - Eyes must be closed for at least 2 consecutive frames to count as a blink
   - Prevents false positives from measurement noise

**Algorithm Flow:**
```
For each frame:
  1. Detect face landmarks
  2. Extract eye landmarks (6 points per eye)
  3. Calculate EAR for left eye
  4. Calculate EAR for right eye
  5. Average EAR = (left_EAR + right_EAR) / 2
  6. If EAR < threshold:
       Increment frame counter
     Else:
       If frame counter >= 2:
         Count as blink
       Reset frame counter
```

### 4. Blink Rate Calculation

**Metrics Calculated:**

1. **Total Blinks:** Sum of all detected blinks in the video
2. **Blinks per Second:** `total_blinks / video_duration_seconds`
3. **Blinks per Minute:** `blinks_per_second × 60`

**Normal Blink Rate:**
- Average: 15-20 blinks per minute
- Can vary based on activity, concentration, and environment

### 5. Video Processing with OpenCV

**OpenCV (Open Source Computer Vision Library):**

Used for video file handling and frame processing.

**Key Operations:**
- `cv2.VideoCapture()` - Opens and reads video files
- `cap.read()` - Reads individual frames
- `cap.get(cv2.CAP_PROP_FPS)` - Gets video frame rate
- `cv2.putText()` - Overlays text on frames
- `cv2.circle()` - Draws eye landmarks
- `cv2.rectangle()` - Draws progress bar
- `cv2.imshow()` - Displays processed frames

### 6. Statistical Analysis

**Comparative Statistics:**

The application calculates:
- **Absolute Difference:** `reading_blinks - movie_blinks`
- **Percentage Change:** `((reading - movie) / movie) × 100`
- **Interpretation:** Determines which scenario has higher blink rate

**Health Assessment:**
- Compares your rates to normal range (15-20/min)
- Flags abnormally low rates (<10/min)
- Provides recommendations based on findings

---

## Project Structure

```
Module 5/
│
├── main.py                     # Main application (run this)
├── blink_detector.py           # Core blink detection logic
├── blink_tracker.py            # Video processing and tracking
├── requirements.txt            # Python dependencies
├── README.md                   # This file
│
└── Output Files (generated after running):
    ├── movie_blink_results.json      # Movie scenario results
    ├── reading_blink_results.json    # Reading scenario results
    └── blink_rate_comparison.json    # Comparison analysis
```

### File Descriptions:

**main.py**
- Entry point of the application
- Handles command-line arguments and user input
- Orchestrates video processing for both scenarios
- Performs comparative analysis and displays results

**blink_detector.py**
- Contains `BlinkDetector` class
- Implements Eye Aspect Ratio calculation
- Detects blinks frame-by-frame
- Manages MediaPipe Face Mesh model

**blink_tracker.py**
- Contains `BlinkRateTracker` class
- Processes entire video files
- Calculates blink rate statistics
- Handles video visualization and progress display

---

## Output

### Console Output Example:

```
======================================================================
              EYE BLINK RATE DETECTION APPLICATION
======================================================================

======================================================================
                        PROCESSING VIDEOS
======================================================================

[1/2] Processing Movie Watching Video...

============================================================
BLINK RATE TRACKING - MOVIE SCENARIO
============================================================
Video: videos/movie.mp4

Processing video...
Video FPS: 30.00
Total Frames: 1800
Video Duration: 60.00 seconds
Progress: 50% - Frame 900/1800 - Blinks: 8
Progress: 100% - Frame 1800/1800 - Blinks: 15

✓ Processing complete!
Frames processed: 1800/1800
Processing time: 45.23 seconds

[2/2] Processing Document Reading Video...
...

======================================================================
                        COMPARISON RESULTS
======================================================================

----------------------------------------------------------------------
                      MOVIE WATCHING SCENARIO
----------------------------------------------------------------------
Video: videos/movie.mp4
Duration: 60.00 seconds
Total Blinks: 15
Blinks per Second: 0.250
Blinks per Minute: 15.00

----------------------------------------------------------------------
                    DOCUMENT READING SCENARIO
----------------------------------------------------------------------
Video: videos/reading.mp4
Duration: 60.00 seconds
Total Blinks: 10
Blinks per Second: 0.167
Blinks per Minute: 10.00

======================================================================
                            ANALYSIS
======================================================================

Difference in Total Blinks:
  Reading - Movie = -5 blinks

Difference in Blink Rate (per second):
  Reading - Movie = -0.083 blinks/sec

Difference in Blink Rate (per minute):
  Reading - Movie = -5.00 blinks/min
  Percentage Change: -33.3%

----------------------------------------------------------------------
                        INTERPRETATION
----------------------------------------------------------------------

Conclusion: Higher blink rate while WATCHING MOVIES
You blink more frequently when watching movies.

----------------------------------------------------------------------
                      SCIENTIFIC CONTEXT
----------------------------------------------------------------------

Normal blink rate: 15-20 blinks per minute (average)

Research findings:
  - Reading typically REDUCES blink rate (concentration)
  - Screen viewing often REDUCES blink rate (digital eye strain)
  - Movie watching may vary based on engagement level

Your Results:
  Movie watching: 15.00 blinks/min (Normal range)
  Reading: 10.00 blinks/min (Below average)

----------------------------------------------------------------------
                        RECOMMENDATIONS
----------------------------------------------------------------------

⚠ Your blink rate is below normal in one or both scenarios!

Consider:
  - Taking regular breaks (20-20-20 rule)
  - Adjusting screen brightness
  - Using artificial tears if eyes feel dry
  - Ensuring proper lighting

======================================================================
Results saved to: blink_rate_comparison.json
======================================================================
```

### JSON Output Files:

**movie_blink_results.json:**
```json
{
    "start_time": "2026-02-23 14:30:00",
    "scenario": "Movie",
    "video_path": "videos/movie.mp4",
    "video_fps": 30.0,
    "video_duration": 60.0,
    "end_time": "2026-02-23 14:31:00",
    "total_blinks": 15,
    "frames_processed": 1800,
    "actual_duration_seconds": 60.0,
    "processing_time_seconds": 45.23,
    "blinks_per_second": 0.25,
    "blinks_per_minute": 15.0
}
```



