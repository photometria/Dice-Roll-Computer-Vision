# Computer Vision Dice Roll Detector

A MATLAB program that uses a webcam to detect a physical dice roll and determine the number rolled.
 
This was part of a group project where we worked together to build a physical board game. My main responsibility was the **dice detection system**, which allowed the game to automatically determine the result of a physical dice roll. I also built the **dice tower** and the **calibration** setup that goes with it.
 
Everything here is tuned to one specific setup: our board, and our relative camera position.

## How it works

```text
┌──────────────┐
│  USB Webcam  │
└──────┬───────┘
       │
       ▼
┌──────────────┐
│ Image Capture│
└──────┬───────┘
       │
       ▼
┌──────────────┐
│ ROI Cropping │
└──────┬───────┘
       │
       ▼
┌──────────────┐
│ RGB Analysis │
└──────┬───────┘
       │
       ▼
┌────────────────────┐
│ Color Thresholding │
└──────────┬─────────┘
           │
           ▼
┌────────────────────┐
│ Image Processing   │
│ • Hole Filling     │
│ • Noise Removal    │
└──────────┬─────────┘
           │
           ▼
┌────────────────────┐
│Connected Components│
└──────────┬─────────┘
           │
           ▼
┌────────────────────┐
│    Pip Count       │
└────────────────────┘
```

The idea is to isolate the pips, clean up the mask, and count the blobs. The number of blobs is the roll.

### 1. Capture and crop

The script connects to the camera by name (`"USB Camera"`), shows a live preview for 3 seconds so the tray can be positioned, then grabs a single frame with `snapshot`.

The webcam sees far more than the dice tray, so the frame is cropped to the region where the die lands. These coordinates came straight from MATLAB's `imcrop` (hence the ugly first number) and are only valid for our camera placement.

```matlab
diceRegion = [4.99999999999993 235 305 242];
diceImage = imcrop(frame, diceRegion);
```

### 2. Threshold on color ratios

Rather than thresholding raw pixel values, the program compares the green channel against red and blue. A pixel counts as part of a pip only if green is at most 5% of both.

```matlab
greenToRed  = greenLayer ./ redLayer;
greenToBlue = greenLayer ./ blueLayer;

greenToRed(isnan(greenToRed)) = 0;
greenToBlue(isnan(greenToBlue)) = 0;

dotMask = greenToBlue <= 0.05 & greenToRed <= 0.05;
```

This is stricter than it looks. The image is 8-bit, so for dark pixels a ratio under 0.05 basically means the green channel is zero. The `isnan` lines matter too: a pure black pixel gives 0/0, which is `NaN`, and gets set to 0 so it passes the test. The net effect is that the mask keeps the near-black pixels of the pips and rejects the die body, the tray, and most glare. I don't remember exactly how I landed on 0.05, but this is the behavior it gives on our setup.

### 3. Clean up the mask

The raw mask is noisy. `imfill` closes holes inside detected pips, and `bwareaopen` removes any blob smaller than 50 pixels.

```matlab
dotMask = imfill(dotMask, 'holes');
dotMask = bwareaopen(dotMask, 50);
```

### 4. Count the pips

If nothing survives the cleanup, the script prints `No dice dots were detected.` Otherwise each remaining connected region is one pip, and the script prints the count and shows the final mask in a figure titled with the result.

```matlab
dotTable = regionprops('table', dotMask, 'BoundingBox');
rollValue = height(dotTable);   % e.g. "Number rolled: 5"
```

## Calibration

`CalibrateScript.m` is a helper for checking the camera position. Two green markers sit on the board, and the script looks for them in a separate, larger crop of the tray (`[349 79 368 433]`).

Markers are found with a single ratio test: green must be at least 1.5 times red.

```matlab
markerMask = greenRed >= 1.5;
markerMask = bwareaopen(markerMask, 1000);
markerMask = imfill(markerMask, 'holes');
```

The 1000-pixel noise cutoff is much larger than the 50 used for pips, since the markers are big. The mask is displayed, and the script then counts the detected regions:

- **One marker:** prints `System is calibrated.`
- **Two markers:** finds the center of each bounding box and prints the distance between them.
- **Anything else:** prints a warning that an unexpected number of markers was detected.

The distance is the standard Euclidean formula:

```text
d = √((x₂ - x₁)² + (y₂ - y₁)²)
```

The script only prints the distance. It doesn't compare it to a stored value, so you check it against a number you noted when the setup was working. If it changes, the camera has probably moved and the crop regions may need redoing.

## Running it

You need MATLAB with the Image Processing Toolbox and the MATLAB Support Package for USB Webcams. Both scripts call `webcamlist` and then connect to a camera named `"USB Camera"`, so if your webcam shows up under a different name, change it in both scripts.

Plug in the webcam and point it at the board, then run `CalibrateScript.m` and check the marker result. Once that looks right, run `FinalDiceRollScript.m`.

## If a roll is misread

- **"No dice dots were detected"** usually means the crop is off, the lighting changed enough that the pips no longer pass the threshold, or the camera name is wrong and you're not seeing the tray you think you are.
- **Too few pips** can mean two pips merged into one blob, or a pip was small enough (under 50 pixels) to get removed as noise.
- **Too many pips** usually means a shadow or dark spot is passing the threshold. The script does not check that the result is between 1 and 6, so a bad count will be reported as-is.
- **Everything is suddenly wrong** after bumping the table or camera. Rerun the calibration script and compare the marker distance to your known good value.

## Limitations

- Both crop regions and all thresholds are hardcoded, so a new camera position or very different lighting will break detection.
- It takes one snapshot per run rather than watching the feed, so you run it after the die has stopped.
- It handles a single die only, and overlapping or hidden pips will throw off the count.

## If I kept working on it

- Find the dice region automatically instead of hardcoding it
- Use adaptive thresholds so lighting matters less
- Reject any result outside 1 to 6 and retake the image
- Check pip size and shape, not just blob count, to reject false positives
- Compare the calibration distance against a stored reference automatically
- Add support for multiple dice
