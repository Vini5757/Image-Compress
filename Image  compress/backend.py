# backend.py
from flask import Flask, request, jsonify, send_file
from PIL import Image
import os
from werkzeug.utils import secure_filename
import pikepdf   # Better for PDF compression

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
COMPRESSED_FOLDER = "compressed"
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "pdf"}

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["COMPRESSED_FOLDER"] = COMPRESSED_FOLDER

# Create folders if not exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(COMPRESSED_FOLDER, exist_ok=True)


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route("/upload", methods=["POST"])
def upload_file():
    if "file" not in request.files:
        return jsonify({"error": "No file part"}), 400
    
    file = request.files["file"]
    
    if file.filename == "":
        return jsonify({"error": "No selected file"}), 400

    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        file_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
        file.save(file_path)

        extension = filename.rsplit(".", 1)[1].lower()
        compressed_path = os.path.join(app.config["COMPRESSED_FOLDER"], filename)

        # Compress IMAGE
        if extension in ["jpg", "jpeg", "png", "gif"]:
            img = Image.open(file_path)
            img.save(compressed_path, optimize=True, quality=60)

        # Compress PDF
        elif extension == "pdf":
            pdf = pikepdf.open(file_path)
            pdf.save(compressed_path, optimize_version=True)
            pdf.close()

        original_size = os.path.getsize(file_path) / (1024 * 1024)
        compressed_size = os.path.getsize(compressed_path) / (1024 * 1024)

        return jsonify({
            "message": "File uploaded and compressed successfully",
            "original_size_MB": round(original_size, 2),
            "compressed_size_MB": round(compressed_size, 2),
            "compressed_file": f"/download/{filename}"
        })
    else:
        return jsonify({"error": "File type not allowed"}), 400


@app.route("/download/<filename>", methods=["GET"])
def download_file(filename):
    return send_file(os.path.join(app.config["COMPRESSED_FOLDER"], filename), as_attachment=True)


if __name__ == "__main__":
    app.run(debug=True)
