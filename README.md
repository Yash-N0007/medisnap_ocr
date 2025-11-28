# 📸 MediSnap OCR  
### *AI-Powered Medicine Information Extraction Using OCR + Gemini AI*

MediSnap OCR is a lightweight, smart OCR application that extracts text from medicine packages and generates a clean medical summary using **EasyOCR** + **Gemini AI**.  
The project includes a **Flask backend** and a fully functional **Android WebView mobile app wrapper**.

---

## 🚀 Features

### 🔍 **1. OCR Engine (EasyOCR)**
- Automatic rotation detection (0°, 90°, 180°, 270°)  
- Noise filtering & cleaned text extraction  
- Bounding-box scoring (confidence × size)  
- Returns:
  - Cleaned OCR text  
  - Confidence levels  
  - Final OCR-processed output  

### 🤖 **2. AI Medical Summary (Gemini API)**
Extracted OCR text is processed with a structured prompt to generate:  
- Medicine name  
- Dosage & strength  
- Composition  
- Uses  
- Side effects  
- Precautions & warnings  
- Directions for use  
- Optional: Hindi translation  

Missing information is filled using Gemini’s medical knowledge.

### 🖥 **3. Flask Web Application**
- Image upload  
- Real-time OCR  
- Medical summary generation  
- Text output page  
- Options to:
  - Download PDF  
  - Download OCR output text  
  - Re-upload another image  

### 📱 **4. Mobile App (Android WebView)**
- Java-based WebView wrapper  
- Supports image upload using file chooser  
- Supports file download (PDF & text)  
- Auto-scale web UI for mobile  

---

## 🏗️ System Workflow

```
User Upload → Flask Backend → EasyOCR Processing
          ↓                       ↓
   Gemini AI Summary        Clean OCR Text
          ↓                       ↓
            Web UI / Mobile App Output
          ↓
          PDF / Text Export (HTML→PDF)
```


---

## 📦 Core Components

### **1. OCR_Model/**
Contains functions for:
- Running EasyOCR  
- Selecting best rotated output  
- Extracting cleaned text blocks  
- Scoring text by bounding-box area  

### **2. app/**
Flask backend:
- `/upload` → Upload image  
- `/process` → Runs OCR + Gemini  
- `/download_pdf` → Export PDF  
- `/download_text` → Export text  

### **3. Android App**
- Single-activity WebView app  
- Loads Flask deployment URL  
- Handles image uploads  
- Enables downloading of results  
