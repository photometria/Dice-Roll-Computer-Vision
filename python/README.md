# Dice Roll Computer Vision

Read standard six-sided dice from an overhead photo. The Python reader finds separated light dice on a darker surface, prints their values from left to right and saves a labeled image.

I originally built the webcam reader in MATLAB for a team board game. The Python version uses OpenCV to find multiple dice anywhere in a still image, without a fixed camera crop.

## Try it

Run these commands from the repository root with Python 3.12. A virtual environment is recommended.

```sh
python -m pip install -r requirements.txt
python python/read_dice.py roll.png --output annotated.png
```

```text
Recognized dice (left to right): [2, 5]
Annotated image: annotated.png
```

| Synthetic input | Reader output |
| --- | --- |
| ![Two dice showing two and five](../roll.png) | ![Detected faces with pip centers and values](../example-output.png) |

Green boxes mark candidate faces. Yellow dots mark detected pips. A question mark means the reader found zero or more than six pips on that face, so it skips that face in the printed list. An empty list means no values were recognized.

## Read your own photo

```sh
python python/read_dice.py "my roll.jpg" --output result.png
```

Choose a new PNG or JPEG output filename for each run. The reader refuses to overwrite files. Without `--output`, the reader writes `dice_result.png` in the current directory.

If a dim die is missing, try lowering the face brightness cutoff. If the background blends into the dice, raise it. The default is 165 on a scale of 0 to 255.

```sh
python python/read_dice.py "my roll.jpg" --threshold 140 --output dim.png
```

## How it works

1. Convert the image to grayscale and blur it to reduce noise.
2. Apply the brightness cutoff and keep contours that look like square die faces.
3. Use Otsu’s method on each face separately to distinguish dark pips from the face.
4. Count connected regions after filtering by relative area and shape, then label each face.

The reader assumes dark pips, clear gaps between dice and a nearly overhead view. Touching dice, glare, patterned backgrounds and steep angles can cause missed or incorrect counts. It counts spots without checking their arrangement, so other square objects can produce false positives.

## Tests

```sh
python -m unittest discover -s python -v
```

The tests use synthetic images to check all six values, left-to-right ordering, dim faces, invalid pip counts and empty scenes. They also verify that annotation leaves the input unchanged. These checks do not measure accuracy on real photographs.

## Original MATLAB project

The [webcam reader](../src/finaldicerollscript.m) processes one die in a fixed region of the game board. The [calibration script](../src/Calibrate%20Script.m) uses two green markers to check camera position. Both scripts are independent of the Python reader.
