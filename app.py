from flask import Flask, request, render_template, send_file
import cv2
import numpy as np
import google.generativeai as genai
import markdown
from io import BytesIO
import requests
import base64
import os
from OCR_Model import run_best_rotation_ocr  # Uses cleaned version with encoded image

app = Flask(__name__)
os.makedirs("downloads", exist_ok=True)
ocr_image_path = "downloads/ocr_result.jpg"

# 🔐 Gemini API key
genai.configure(api_key="AIzaSyB7qEFoRtfWYoVkoM1tz1j-Re7FoiO6Hu4")


# Generate a well-structured Gemini prompt
def generate_gemini_prompt(ocr_details, language):
    ocr_details = sorted(ocr_details, key=lambda x: x['bbox_area'], reverse=True)

    prompt = "The following texts were detected from a photo of a medicine box using OCR.\n\n"
    for i, entry in enumerate(ocr_details, 1):
        prompt += f"{i}. Text: \"{entry['text']}\" | Confidence: {entry['confidence']} | BBox Area: {entry['bbox_area']}\n"

    prompt += """
Please analyze the texts and generate a formal medicine summary including:
1. Medicine Name
2. Form (Tablet, Syrup, Gel, etc.)
3. Strength (e.g., 500mg, 5ml)
4. Quantity in the Pack
5. Common Uses
6. Recommended Dosage
7. Side Effects
8. Warnings and Precautions

Rules:
- Do NOT mention OCR stats or technical details
- If any information is missing - do not say it is missing - directly take it from the internet
- Use accurate and professional medical language
- End with: 'Refer to packaging or consult a pharmacist for confirmation.'
"""

    if language == 'hi':
        prompt += """
\n\nTranslate the entire output into **Hindi** only.
Use formal and medically accurate Hindi. Do not include any English.
"""
    return prompt


# Core function to get summary + encoded image
def get_medicine_info_from_image(image, language):
    model = genai.GenerativeModel("models/gemini-1.5-pro-latest")
    boxed_image, ocr_details, encoded_image = run_best_rotation_ocr(image)

    # Save the boxed image for download route
    cv2.imwrite(ocr_image_path, boxed_image)

    # Generate Gemini prompt
    prompt = generate_gemini_prompt(ocr_details, language)

    try:
        response = model.generate_content(prompt)
        return response.text, encoded_image
    except Exception as e:
        return f"Error: {str(e)}", encoded_image


# Upload and display result
@app.route('/', methods=['GET', 'POST'])
def upload_image():
    if request.method == 'POST':
        file = request.files['image']
        if not file:
            return "No file uploaded", 400
        language = request.form.get('language', 'en')

        # Decode the uploaded image
        img = cv2.imdecode(np.frombuffer(file.read(), np.uint8), cv2.IMREAD_COLOR)
        raw_info, encoded_img = get_medicine_info_from_image(img, language)
        html_info = markdown.markdown(raw_info)

        return render_template('result.html', info=html_info, image=encoded_img)

    return render_template('upload.html')


# Download the annotated image
@app.route('/download_ocr_image')
def download_ocr_image():
    return send_file(ocr_image_path, as_attachment=True)


# Generate downloadable PDF using PDFShift API
@app.route('/download_pdf')
def download_pdf():
    content = request.args.get('info', '')
    html = f"<html><body><h1>Medicine Info</h1>{content}</body></html>"
    response = requests.post(
        "https://api.pdfshift.io/v3/convert/pdf",
        auth=('api', "sk_6037396c7aeeb3e510e412de1bf669f32e9e69ce"),
        json={"source": html}
    )
    if response.status_code != 200:
        return "PDF generation failed", 500
    return send_file(BytesIO(response.content), download_name="medicine_info.pdf", as_attachment=True)


# Run the app
if __name__ == '__main__':
    app.run(debug=True)