"""Read separated light dice with dark pips, photographed from overhead."""

import argparse
from pathlib import Path

import cv2
import numpy as np


def read_dice(image, face_threshold=165):
    """Return recognized values in left-to-right order and an annotated BGR copy."""
    if not 0 <= face_threshold <= 255:
        raise ValueError("Face threshold must be between 0 and 255.")
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    smooth = cv2.GaussianBlur(gray, (5, 5), 0)
    _, faces = cv2.threshold(smooth, face_threshold, 255, cv2.THRESH_BINARY)
    contours, _ = cv2.findContours(faces, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    annotated = image.copy()
    values = []

    for contour in sorted(contours, key=lambda c: cv2.boundingRect(c)[0]):
        area = cv2.contourArea(contour)
        width, height = cv2.minAreaRect(contour)[1]
        if area < 150 or min(width, height) < 0.7 * max(width, height):
            continue
        if area < 0.75 * width * height:
            continue

        x, y, w, h = cv2.boundingRect(contour)
        crop = gray[y:y+h, x:x+w]
        face = np.zeros_like(crop)
        cv2.drawContours(face, [contour], -1, 255, cv2.FILLED, offset=(-x, -y))
        # Estimate a separate pip threshold for each face.
        threshold, _ = cv2.threshold(crop[face > 0], 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        mask = ((crop <= threshold) & (face > 0)).astype(np.uint8)
        count, _, stats, centers = cv2.connectedComponentsWithStats(mask)
        pips = []
        for i in range(1, count):
            _, _, pw, ph, pixels = stats[i]
            if 0.006 <= pixels / area <= 0.09 and min(pw, ph) >= 0.6 * max(pw, ph):
                cx, cy = centers[i]
                pips.append((x + round(cx), y + round(cy)))

        label = "?"
        if 1 <= len(pips) <= 6:
            label = str(len(pips))
            values.append(len(pips))
        for center in pips:
            cv2.circle(annotated, center, 3, (0, 200, 255), -1)
        cv2.rectangle(annotated, (x, y), (x+w-1, y+h-1), (0, 200, 0), 2)
        cv2.putText(annotated, label, (x, max(18, y-5)), cv2.FONT_HERSHEY_SIMPLEX,
                    0.7, (0, 200, 0), 2)
    return values, annotated


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    parser.add_argument("--output", type=Path, default=Path("dice_result.png"))
    parser.add_argument("--threshold", type=int, default=165,
                        help="Face brightness cutoff from 0 to 255 (default 165)")
    args = parser.parse_args()
    if not 0 <= args.threshold <= 255:
        parser.error("--threshold must be between 0 and 255.")
    if not args.image.is_file():
        parser.error(f"Input file not found: {args.image}")
    if args.output.suffix.lower() not in {".png", ".jpg", ".jpeg"}:
        parser.error("Use a PNG or JPEG output filename.")
    if args.output.exists():
        parser.error("Output already exists. Choose a new filename with --output.")
    photo = cv2.imread(str(args.image))
    if photo is None:
        parser.error(f"Could not read {args.image}")
    values, result = read_dice(photo, args.threshold)
    try:
        ok, encoded = cv2.imencode(args.output.suffix.lower(), result)
        if not ok:
            parser.error(f"Could not encode {args.output}")
        with args.output.open("xb") as output:
            output.write(encoded.tobytes())
    except (OSError, cv2.error) as exc:
        parser.error(f"Could not save {args.output}: {exc}")
    print("Recognized dice (left to right):", values)
    print("Annotated image:", args.output)
