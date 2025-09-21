from fastapi import FastAPI, File, UploadFile, Request
from fastapi.responses import HTMLResponse, FileResponse
from fpdf import FPDF
import shutil
import os
import tempfile

app = FastAPI()

# Temporary folder for uploads and PDFs
UPLOAD_FOLDER = tempfile.mkdtemp()

# Serve frontend HTML
@app.get("/", response_class=HTMLResponse)
async def index():
    return """
    <!DOCTYPE html>
    <html lang="en">
    <head>
    <meta charset="UTF-8">
    <title>Image to PDF</title>
    <style>
    body {
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        background: linear-gradient(135deg, #71b7e6, #9b59b6);
        margin: 0;
        display: flex;
        justify-content: center;
        align-items: center;
        height: 100vh;
    }

    .container {
        background: #fff;
        padding: 40px 30px;
        border-radius: 15px;
        box-shadow: 0 10px 25px rgba(0,0,0,0.2);
        text-align: center;
        width: 380px;
        max-width: 90vw;
        transition: transform 0.3s ease;
    }

    .container:hover {
        transform: translateY(-5px);
    }

    h2 {
        margin-bottom: 25px;
        color: #333;
        font-size: 24px;
    }

    input[type="file"] {
        display: none;
    }

    label.upload-label {
        display: inline-block;
        padding: 12px 25px;
        background: #007bff;
        color: white;
        border-radius: 8px;
        cursor: pointer;
        font-weight: bold;
        transition: background 0.3s ease;
    }

    label.upload-label:hover {
        background: #0056b3;
    }

    button {
        display: inline-block;
        margin-top: 20px;
        padding: 12px 25px;
        font-size: 16px;
        font-weight: bold;
        border: none;
        border-radius: 8px;
        background: #28a745;
        color: white;
        cursor: pointer;
        transition: background 0.3s ease;
    }

    button:hover {
        background: #1e7e34;
    }

    a#downloadLink {
        display: none;
        margin-top: 15px;
        text-decoration: none;
        padding: 12px 25px;
        background: #ffc107;
        color: #333;
        border-radius: 8px;
        font-weight: bold;
        display: inline-block;
        transition: background 0.3s ease;
    }

    a#downloadLink:hover {
        background: #e0a800;
    }

    p#fileName {
        margin-top: 10px;
        font-size: 14px;
        color: #555;
        word-break: break-all;
    }
    </style>
    </head>
    <body>

    <div class="container">
    <h2>Convert Image to PDF</h2>
    
    <label class="upload-label" for="imageInput">Choose Image</label>
    <input type="file" id="imageInput" accept="image/*" />
    <p id="fileName"></p>

    <button onclick="uploadImage()">Generate PDF</button>
    <br>
    <a id="downloadLink" download="file.pdf">Download PDF</a>
    </div>

    <script>
    const input = document.getElementById('imageInput');
    const fileName = document.getElementById('fileName');
    const downloadLink = document.getElementById('downloadLink');

    input.addEventListener('change', () => {
        if(input.files.length > 0) {
            fileName.textContent = `Selected: ${input.files[0].name}`;
        } else {
            fileName.textContent = '';
        }
    });

    async function uploadImage() {
        if (input.files.length === 0) {
            alert("Please select an image.");
            return;
        }

        const file = input.files[0];
        const formData = new FormData();
        formData.append("file", file);

        const res = await fetch("/generate-pdf", {
            method: "POST",
            body: formData
        });

        if (res.ok) {
            const blob = await res.blob();
            const url = URL.createObjectURL(blob);
            downloadLink.href = url;
            downloadLink.style.display = "inline-block";
            downloadLink.click(); // optional auto-download
        } else {
            alert("Failed to generate PDF.");
        }
    }
    </script>

    </body>
    </html>

    """

# Endpoint to generate PDF from uploaded image
@app.post("/generate-pdf")
async def generate_pdf(file: UploadFile = File(...)):
    image_path = os.path.join(UPLOAD_FOLDER, file.filename)
    with open(image_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    pdf_path = os.path.join(UPLOAD_FOLDER, "output.pdf")
    pdf = FPDF()
    pdf.add_page()
    pdf.image(image_path, x=10, y=10, w=180)  # adjust size if needed
    pdf.output(pdf_path, "F")

    return FileResponse(pdf_path, filename=file.filename+".pdf", media_type="application/pdf")
