from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import HTMLResponse, FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import sqlite3
import os
import shutil
from master import get_master

app = FastAPI(title="Distributed Image Processing Pipeline")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize master node
master = get_master()

# Create uploads directory
os.makedirs("uploads", exist_ok=True)
os.makedirs("static", exist_ok=True)

@app.get("/", response_class=HTMLResponse)
async def index():
    """Serve the main page"""
    return """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Distributed Image Processing Pipeline</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        
        .container {
            max-width: 1400px;
            margin: 0 auto;
        }
        
        header {
            text-align: center;
            color: white;
            margin-bottom: 30px;
        }
        
        h1 {
            font-size: 2.5em;
            margin-bottom: 10px;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        }
        
        .subtitle {
            font-size: 1.1em;
            opacity: 0.9;
        }
        
        .dashboard {
            background: white;
            border-radius: 15px;
            padding: 30px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.3);
            margin-bottom: 30px;
        }
        
        .workers-status {
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 20px;
            background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
            border-radius: 10px;
            color: white;
            margin-bottom: 30px;
        }
        
        .workers-info h3 {
            margin-bottom: 10px;
            font-size: 1.3em;
        }
        
        .worker-count {
            font-size: 3em;
            font-weight: bold;
        }
        
        .worker-list {
            display: flex;
            gap: 10px;
            flex-wrap: wrap;
        }
        
        .worker-badge {
            background: rgba(255,255,255,0.2);
            padding: 8px 15px;
            border-radius: 20px;
            font-size: 0.9em;
            backdrop-filter: blur(10px);
        }
        
        .upload-section {
            background: #f8f9fa;
            padding: 30px;
            border-radius: 10px;
            margin-bottom: 30px;
        }
        
        .upload-area {
            border: 3px dashed #667eea;
            border-radius: 10px;
            padding: 40px;
            text-align: center;
            cursor: pointer;
            transition: all 0.3s;
        }
        
        .upload-area:hover {
            background: #f0f4ff;
            border-color: #764ba2;
        }
        
        .upload-area.dragover {
            background: #e8f0fe;
            border-color: #4285f4;
        }
        
        input[type="file"] {
            display: none;
        }
        
        .upload-icon {
            font-size: 4em;
            margin-bottom: 15px;
        }
        
        .btn {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 12px 30px;
            border: none;
            border-radius: 25px;
            font-size: 1.1em;
            cursor: pointer;
            transition: transform 0.2s;
            margin-top: 15px;
        }
        
        .btn:hover {
            transform: scale(1.05);
        }
        
        .btn:disabled {
            opacity: 0.5;
            cursor: not-allowed;
        }
        
        .results-section {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 30px;
            margin-bottom: 30px;
        }
        
        .image-container {
            background: white;
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }
        
        .image-container h3 {
            margin-bottom: 15px;
            color: #333;
        }
        
        .image-container img {
            width: 100%;
            border-radius: 8px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }
        
        .placeholder {
            background: #f0f0f0;
            height: 400px;
            display: flex;
            align-items: center;
            justify-content: center;
            color: #999;
            border-radius: 8px;
        }
        
        .progress-section {
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            margin-bottom: 30px;
        }
        
        .progress-bar-container {
            background: #e0e0e0;
            height: 40px;
            border-radius: 20px;
            overflow: hidden;
            position: relative;
            margin: 20px 0;
        }
        
        .progress-bar {
            height: 100%;
            background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
            width: 0%;
            transition: width 0.3s;
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-weight: bold;
        }
        
        @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.5; }
        }
        
        .progress-bar.active {
            animation: pulse 1.5s infinite;
        }
        
        .status-text {
            text-align: center;
            margin: 15px 0;
            font-size: 1.1em;
            color: #555;
        }
        
        .metadata-btn {
            background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
            margin-top: 15px;
        }
        
        .modal {
            display: none;
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(0,0,0,0.7);
            z-index: 1000;
            align-items: center;
            justify-content: center;
        }
        
        .modal.active {
            display: flex;
        }
        
        .modal-content {
            background: white;
            padding: 30px;
            border-radius: 15px;
            max-width: 800px;
            max-height: 80vh;
            overflow-y: auto;
            position: relative;
        }
        
        .close-btn {
            position: absolute;
            top: 15px;
            right: 15px;
            font-size: 2em;
            cursor: pointer;
            color: #999;
        }
        
        .close-btn:hover {
            color: #333;
        }
        
        .metadata-table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
        }
        
        .metadata-table th,
        .metadata-table td {
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }
        
        .metadata-table th {
            background: #667eea;
            color: white;
        }
        
        .metadata-table tr:hover {
            background: #f5f5f5;
        }
        
        .spinner {
            border: 4px solid #f3f3f3;
            border-top: 4px solid #667eea;
            border-radius: 50%;
            width: 40px;
            height: 40px;
            animation: spin 1s linear infinite;
            margin: 20px auto;
        }
        
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>🖼️ Distributed Image Processing Pipeline</h1>
            <p class="subtitle">Powered by Apache Kafka & Computer Vision</p>
        </header>
        
        <div class="dashboard">
            <div class="workers-status">
                <div class="workers-info">
                    <h3>Active Workers</h3>
                    <div class="worker-count" id="workerCount">0</div>
                </div>
                <div class="worker-list" id="workerList"></div>
            </div>
            
            <div class="upload-section">
                <h2 style="margin-bottom: 20px; color: #333;">📤 Upload Image for Processing</h2>
                <div class="upload-area" id="uploadArea">
                    <div class="upload-icon">📁</div>
                    <p style="font-size: 1.2em; margin-bottom: 10px;">Drag & Drop your image here</p>
                    <p style="color: #666;">or click to browse (Min: 1024x1024 pixels)</p>
                    <input type="file" id="fileInput" accept="image/*">
                    <button class="btn" onclick="document.getElementById('fileInput').click()">
                        Choose File
                    </button>
                </div>
                <div id="fileName" style="margin-top: 15px; text-align: center; color: #555;"></div>
                <div style="text-align: center;">
                    <button class="btn" id="uploadBtn" onclick="uploadImage()" disabled>
                        🚀 Start Processing
                    </button>
                </div>
            </div>
        </div>
        
        <div class="progress-section" id="progressSection" style="display: none;">
            <h2 style="margin-bottom: 20px; color: #333;">⚙️ Processing Status</h2>
            <div class="status-text" id="statusText">Initializing...</div>
            <div class="progress-bar-container">
                <div class="progress-bar active" id="progressBar">0%</div>
            </div>
            <div style="text-align: center; color: #666;" id="tileInfo"></div>
            <div style="text-align: center;">
                <button class="btn metadata-btn" id="metadataBtn" onclick="showMetadata()" style="display: none;">
                    📊 View Metadata
                </button>
            </div>
        </div>
        
        <div class="results-section">
            <div class="image-container">
                <h3>📥 Original Image</h3>
                <div class="placeholder" id="originalPlaceholder">
                    No image uploaded yet
                </div>
                <img id="originalImage" style="display: none;">
            </div>
            
            <div class="image-container">
                <h3>✨ Processed Image (Sepia Filter)</h3>
                <div class="placeholder" id="processedPlaceholder">
                    Waiting for processing...
                </div>
                <img id="processedImage" style="display: none;">
            </div>
        </div>
    </div>
    
    <div class="modal" id="metadataModal">
        <div class="modal-content">
            <span class="close-btn" onclick="closeMetadata()">&times;</span>
            <h2>📊 Processing Metadata</h2>
            <div id="metadataContent">
                <div class="spinner"></div>
            </div>
        </div>
    </div>
    
    <script>
        let currentJobId = null;
        let selectedFile = null;
        
        // Update worker status every 3 seconds
        setInterval(updateWorkers, 3000);
        updateWorkers();
        
        // File upload handling
        const uploadArea = document.getElementById('uploadArea');
        const fileInput = document.getElementById('fileInput');
        const uploadBtn = document.getElementById('uploadBtn');
        
        uploadArea.addEventListener('dragover', (e) => {
            e.preventDefault();
            uploadArea.classList.add('dragover');
        });
        
        uploadArea.addEventListener('dragleave', () => {
            uploadArea.classList.remove('dragover');
        });
        
        uploadArea.addEventListener('drop', (e) => {
            e.preventDefault();
            uploadArea.classList.remove('dragover');
            const files = e.dataTransfer.files;
            if (files.length > 0) {
                handleFileSelect(files[0]);
            }
        });
        
        fileInput.addEventListener('change', (e) => {
            if (e.target.files.length > 0) {
                handleFileSelect(e.target.files[0]);
            }
        });
        
        function handleFileSelect(file) {
            if (!file.type.startsWith('image/')) {
                alert('Please select an image file');
                return;
            }
            
            selectedFile = file;
            document.getElementById('fileName').textContent = `Selected: ${file.name}`;
            uploadBtn.disabled = false;
            
            // Preview original image
            const reader = new FileReader();
            reader.onload = (e) => {
                const img = document.getElementById('originalImage');
                img.src = e.target.result;
                img.style.display = 'block';
                document.getElementById('originalPlaceholder').style.display = 'none';
            };
            reader.readAsDataURL(file);
        }
        
        async function updateWorkers() {
            try {
                const response = await fetch('/workers');
                const workers = await response.json();
                
                document.getElementById('workerCount').textContent = workers.length;
                
                const workerList = document.getElementById('workerList');
                workerList.innerHTML = workers.map(w => 
                    `<div class="worker-badge">⚡ ${w}</div>`
                ).join('');
            } catch (error) {
                console.error('Error fetching workers:', error);
            }
        }
        
        async function uploadImage() {
            if (!selectedFile) {
                alert('Please select a file first');
                return;
            }
            
            const formData = new FormData();
            formData.append('file', selectedFile);
            
            uploadBtn.disabled = true;
            document.getElementById('progressSection').style.display = 'block';
            document.getElementById('statusText').textContent = 'Uploading image...';
            
            try {
                const response = await fetch('/upload', {
                    method: 'POST',
                    body: formData
                });
                
                if (!response.ok) {
                    const error = await response.json();
                    throw new Error(error.detail);
                }
                
                const result = await response.json();
                currentJobId = result.job_id;
                
                document.getElementById('statusText').textContent = 'Processing tiles...';
                
                // Start polling for progress
                pollProgress();
            } catch (error) {
                alert('Error uploading image: ' + error.message);
                uploadBtn.disabled = false;
                document.getElementById('progressSection').style.display = 'none';
            }
        }
        
        async function pollProgress() {
            if (!currentJobId) return;
            
            try {
                const response = await fetch(`/status/${currentJobId}`);
                const status = await response.json();
                
                if (!status) {
                    setTimeout(pollProgress, 1000);
                    return;
                }
                
                const progress = status.progress.toFixed(1);
                document.getElementById('progressBar').style.width = progress + '%';
                document.getElementById('progressBar').textContent = progress + '%';
                document.getElementById('tileInfo').textContent = 
                    `Tiles: ${status.received_tiles} / ${status.total_tiles}`;
                
                if (status.status === 'completed' && status.output_path) {
                    document.getElementById('statusText').textContent = '✅ Processing Complete!';
                    document.getElementById('progressBar').classList.remove('active');
                    
                    // Load processed image
                    const img = document.getElementById('processedImage');
                    img.src = `/output/${currentJobId}?t=${Date.now()}`;
                    img.style.display = 'block';
                    document.getElementById('processedPlaceholder').style.display = 'none';
                    
                    // Show metadata button
                    document.getElementById('metadataBtn').style.display = 'inline-block';
                    
                    // Re-enable upload
                    uploadBtn.disabled = false;
                } else {
                    setTimeout(pollProgress, 1000);
                }
            } catch (error) {
                console.error('Error polling progress:', error);
                setTimeout(pollProgress, 1000);
            }
        }
        
        async function showMetadata() {
            if (!currentJobId) return;
            
            document.getElementById('metadataModal').classList.add('active');
            document.getElementById('metadataContent').innerHTML = '<div class="spinner"></div>';
            
            try {
                const response = await fetch(`/metadata/${currentJobId}`);
                const data = await response.json();
                
                let html = '<h3>Job Information</h3>';
                html += '<table class="metadata-table"><tr><th>Property</th><th>Value</th></tr>';
                html += `<tr><td>Job ID</td><td>${data.job.job_id}</td></tr>`;
                html += `<tr><td>Filename</td><td>${data.job.original_filename}</td></tr>`;
                html += `<tr><td>Dimensions</td><td>${data.job.image_width} × ${data.job.image_height}</td></tr>`;
                html += `<tr><td>Tile Size</td><td>${data.job.tile_size} × ${data.job.tile_size}</td></tr>`;
                html += `<tr><td>Total Tiles</td><td>${data.job.total_tiles}</td></tr>`;
                html += `<tr><td>Processing Time</td><td>${data.job.processing_time.toFixed(2)}s</td></tr>`;
                html += `<tr><td>Created At</td><td>${data.job.created_at}</td></tr>`;
                html += '</table>';
                
                html += '<h3 style="margin-top: 30px;">Tile Processing Details</h3>';
                html += '<table class="metadata-table">';
                html += '<tr><th>Tile ID</th><th>Position</th><th>Worker</th><th>Time (s)</th></tr>';
                data.tiles.forEach(tile => {
                    html += `<tr>`;
                    html += `<td>${tile.tile_id}</td>`;
                    html += `<td>Row ${tile.row}, Col ${tile.col}</td>`;
                    html += `<td>${tile.worker_id}</td>`;
                    html += `<td>${tile.processing_time.toFixed(3)}</td>`;
                    html += `</tr>`;
                });
                html += '</table>';
                
                document.getElementById('metadataContent').innerHTML = html;
            } catch (error) {
                document.getElementById('metadataContent').innerHTML = 
                    '<p style="color: red;">Error loading metadata</p>';
            }
        }
        
        function closeMetadata() {
            document.getElementById('metadataModal').classList.remove('active');
        }
    </script>
</body>
</html>
    """

@app.post("/upload")
async def upload_image(file: UploadFile = File(...)):
    """Upload and process an image"""
    try:
        # Save uploaded file
        file_path = f"uploads/{file.filename}"
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Process image
        job_id = master.process_image(file_path, file.filename)
        
        if job_id is None:
            raise HTTPException(status_code=400, detail="Failed to process image")
        
        return {"job_id": job_id, "message": "Processing started"}
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.get("/status/{job_id}")
async def get_status(job_id: str):
    """Get job status"""
    status = master.get_job_status(job_id)
    return status

@app.get("/workers")
async def get_workers():
    """Get active workers"""
    workers = master.get_active_workers()
    return [w['worker_id'] for w in workers]

@app.get("/workers/detailed")
async def get_workers_detailed():
    """Get detailed worker information"""
    return master.get_active_workers()

@app.get("/output/{job_id}")
async def get_output(job_id: str):
    """Get processed image"""
    status = master.get_job_status(job_id)
    if status and status.get('output_path'):
        return FileResponse(status['output_path'])
    raise HTTPException(status_code=404, detail="Output not found")

@app.get("/metadata/{job_id}")
async def get_metadata(job_id: str):
    """Get job metadata from database"""
    try:
        conn = sqlite3.connect('image_processing.db')
        cursor = conn.cursor()
        
        # Get job info
        cursor.execute('SELECT * FROM jobs WHERE job_id = ?', (job_id,))
        job_row = cursor.fetchone()
        
        if not job_row:
            raise HTTPException(status_code=404, detail="Job not found")
        
        job_columns = [desc[0] for desc in cursor.description]
        job_data = dict(zip(job_columns, job_row))
        
        # Get tiles info
        cursor.execute('SELECT * FROM tiles WHERE job_id = ?', (job_id,))
        tiles_rows = cursor.fetchall()
        tiles_columns = [desc[0] for desc in cursor.description]
        tiles_data = [dict(zip(tiles_columns, row)) for row in tiles_rows]
        
        conn.close()
        
        return {
            "job": job_data,
            "tiles": tiles_data
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)