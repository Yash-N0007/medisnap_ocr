import easyocr
import cv2
import numpy as np
import base64
import os
import math

# Initialize EasyOCR reader (only once)
reader = easyocr.Reader(['en'], gpu=True)

# Rotate image based on the given angle
def rotate_image(image, angle):
    if angle == 0:
        return image
    elif angle == 90:
        return cv2.rotate(image, cv2.ROTATE_90_CLOCKWISE)
    elif angle == 180:
        return cv2.rotate(image, cv2.ROTATE_180)
    elif angle == 270:
        return cv2.rotate(image, cv2.ROTATE_90_COUNTERCLOCKWISE)
    return image

# Extract useful OCR information and filter out noise
def extract_ocr_details(results):
    details = []
    for (bbox, text, prob) in results:
        if prob < 0.5 or len(text.strip()) < 2:
            continue
        (tl, tr, br, bl) = bbox
        width = math.hypot(tr[0] - tl[0], tr[1] - tl[1])
        height = math.hypot(bl[0] - tl[0], bl[1] - tl[1])
        area = width * height
        score = prob * area
        details.append({
            'text': text.strip(),
            'confidence': round(prob, 2),
            'bbox_area': round(area, 2),
            'score': round(score, 2),
            'bbox': bbox
        })
    return details

# Run OCR on the image
def run_ocr(image):
    return extract_ocr_details(reader.readtext(image))

# Run OCR with best rotation and optionally draw bounding boxes
def run_best_rotation_ocr(image, draw_boxes=True):
    best_angle = 0
    best_img = image.copy()
    best_details = run_ocr(image)
    best_score = sum(d['score'] for d in best_details)
    best_token_count = len(best_details)

    if best_score < 5000 or best_token_count < 3:
        for angle in [90, 180, 270]:
            rotated = rotate_image(image, angle)
            details = run_ocr(rotated)
            score = sum(d['score'] for d in details)
            token_count = len(details)

            if token_count >= best_token_count and score > best_score:
                best_score = score
                best_token_count = token_count
                best_img = rotated.copy()
                best_details = details
                best_angle = angle

    if draw_boxes:
        for item in best_details:
            top_left = tuple(map(int, item['bbox'][0]))
            bottom_right = tuple(map(int, item['bbox'][2]))
            cv2.rectangle(best_img, top_left, bottom_right, (0, 255, 0), 2)
            cv2.putText(best_img, item['text'], (top_left[0], top_left[1] - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

    # Encode image to base64 for frontend use
    _, buffer = cv2.imencode('.jpg', best_img)
    encoded_image = base64.b64encode(buffer).decode('utf-8')

    return best_img, best_details, encoded_image