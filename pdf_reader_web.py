#!/usr/bin/env python3
"""
Aplicativo de Leitura de PDF - Versão Web
Um leitor de PDF simples usando Flask para interface web
"""

from flask import Flask, render_template_string, request, jsonify, send_file
from PyPDF2 import PdfReader
import os
import base64
import io

app = Flask(__name__)

# Template HTML completo da aplicação
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Leitor de PDF</title>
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
            max-width: 900px;
            margin: 0 auto;
            background: white;
            border-radius: 15px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            overflow: hidden;
        }
        
        .header {
            background: linear-gradient(135deg, #4CAF50 0%, #45a049 100%);
            color: white;
            padding: 25px;
            text-align: center;
        }
        
        .header h1 {
            font-size: 28px;
            margin-bottom: 10px;
        }
        
        .upload-area {
            padding: 30px;
            text-align: center;
            background: #f8f9fa;
            border-bottom: 2px dashed #dee2e6;
        }
        
        .upload-btn {
            background: #4CAF50;
            color: white;
            padding: 15px 40px;
            border: none;
            border-radius: 8px;
            font-size: 16px;
            cursor: pointer;
            transition: all 0.3s;
            display: inline-block;
        }
        
        .upload-btn:hover {
            background: #45a049;
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(76, 175, 80, 0.4);
        }
        
        #file-input {
            display: none;
        }
        
        .file-info {
            margin-top: 15px;
            color: #666;
            font-size: 14px;
        }
        
        .controls {
            display: flex;
            justify-content: center;
            align-items: center;
            gap: 15px;
            padding: 20px;
            background: #fff;
            border-bottom: 1px solid #eee;
        }
        
        .nav-btn {
            background: #667eea;
            color: white;
            border: none;
            padding: 10px 20px;
            border-radius: 5px;
            cursor: pointer;
            font-size: 14px;
            transition: all 0.3s;
        }
        
        .nav-btn:hover:not(:disabled) {
            background: #5568d3;
            transform: translateY(-2px);
        }
        
        .nav-btn:disabled {
            background: #ccc;
            cursor: not-allowed;
        }
        
        .page-info {
            font-size: 16px;
            color: #333;
            min-width: 150px;
            text-align: center;
        }
        
        .page-input {
            width: 60px;
            padding: 8px;
            border: 2px solid #ddd;
            border-radius: 5px;
            text-align: center;
            font-size: 14px;
        }
        
        .content-area {
            padding: 30px;
            min-height: 400px;
            max-height: 600px;
            overflow-y: auto;
            background: #fafafa;
        }
        
        .pdf-text {
            line-height: 1.8;
            color: #333;
            white-space: pre-wrap;
            font-size: 14px;
        }
        
        .no-file {
            text-align: center;
            color: #999;
            padding: 50px;
            font-size: 18px;
        }
        
        .metadata {
            background: #e3f2fd;
            padding: 15px 30px;
            border-top: 1px solid #eee;
            font-size: 13px;
            color: #1976d2;
        }
        
        .loading {
            text-align: center;
            padding: 50px;
            color: #667eea;
            font-size: 18px;
        }
        
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
        
        .spinner {
            display: inline-block;
            width: 30px;
            height: 30px;
            border: 3px solid #f3f3f3;
            border-top: 3px solid #667eea;
            border-radius: 50%;
            animation: spin 1s linear infinite;
            margin-bottom: 10px;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📚 Leitor de PDF</h1>
            <p>Abra e leia seus arquivos PDF facilmente</p>
        </div>
        
        <div class="upload-area">
            <label for="file-input" class="upload-btn">
                📂 Escolher Arquivo PDF
            </label>
            <input type="file" id="file-input" accept=".pdf">
            <div class="file-info" id="file-info"></div>
        </div>
        
        <div class="controls" id="controls" style="display: none;">
            <button class="nav-btn" id="prev-btn" onclick="previousPage()">◀ Anterior</button>
            <span class="page-info">
                Página <input type="number" class="page-input" id="page-input" value="1" min="1" onchange="goToPage()"> / <span id="total-pages">0</span>
            </span>
            <button class="nav-btn" id="next-btn" onclick="nextPage()">Próxima ▶</button>
        </div>
        
        <div class="content-area" id="content-area">
            <div class="no-file">
                Nenhum arquivo aberto.<br>
                Clique em "Escolher Arquivo PDF" para começar.
            </div>
        </div>
        
        <div class="metadata" id="metadata" style="display: none;"></div>
    </div>
    
    <script>
        let currentFile = null;
        let currentPage = 1;
        let totalPages = 0;
        
        document.getElementById('file-input').addEventListener('change', function(e) {
            const file = e.target.files[0];
            if (file) {
                uploadPDF(file);
            }
        });
        
        function uploadPDF(file) {
            const formData = new FormData();
            formData.append('pdf', file);
            
            document.getElementById('content-area').innerHTML = `
                <div class="loading">
                    <div class="spinner"></div><br>
                    Carregando PDF...
                </div>
            `;
            
            fetch('/upload', {
                method: 'POST',
                body: formData
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    currentFile = data.filename;
                    totalPages = data.total_pages;
                    currentPage = 1;
                    
                    document.getElementById('file-info').textContent = `📄 ${file.name}`;
                    document.getElementById('total-pages').textContent = totalPages;
                    document.getElementById('controls').style.display = 'flex';
                    document.getElementById('page-input').max = totalPages;
                    document.getElementById('page-input').value = 1;
                    
                    if (data.metadata) {
                        document.getElementById('metadata').style.display = 'block';
                        document.getElementById('metadata').textContent = data.metadata;
                    }
                    
                    loadPage(1);
                } else {
                    document.getElementById('content-area').innerHTML = `
                        <div class="no-file" style="color: red;">
                            Erro ao carregar PDF: ${data.error}
                        </div>
                    `;
                }
            })
            .catch(error => {
                document.getElementById('content-area').innerHTML = `
                    <div class="no-file" style="color: red;">
                        Erro: ${error.message}
                    </div>
                `;
            });
        }
        
        function loadPage(pageNum) {
            if (!currentFile) return;
            
            fetch(`/get_page?filename=${encodeURIComponent(currentFile)}&page=${pageNum}`)
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    currentPage = pageNum;
                    document.getElementById('page-input').value = pageNum;
                    document.getElementById('content-area').innerHTML = `
                        <div class="pdf-text">${data.text || '(Página sem texto ou com imagens)'}</div>
                    `;
                    
                    document.getElementById('prev-btn').disabled = pageNum <= 1;
                    document.getElementById('next-btn').disabled = pageNum >= totalPages;
                } else {
                    alert('Erro ao carregar página: ' + data.error);
                }
            })
            .catch(error => {
                alert('Erro: ' + error.message);
            });
        }
        
        function previousPage() {
            if (currentPage > 1) {
                loadPage(currentPage - 1);
            }
        }
        
        function nextPage() {
            if (currentPage < totalPages) {
                loadPage(currentPage + 1);
            }
        }
        
        function goToPage() {
            const pageNum = parseInt(document.getElementById('page-input').value);
            if (pageNum >= 1 && pageNum <= totalPages) {
                loadPage(pageNum);
            } else {
                alert(`Digite um número entre 1 e ${totalPages}`);
            }
        }
    </script>
</body>
</html>
"""

UPLOAD_FOLDER = '/tmp/pdf_uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/upload', methods=['POST'])
def upload_pdf():
    try:
        if 'pdf' not in request.files:
            return jsonify({'success': False, 'error': 'Nenhum arquivo enviado'})
        
        file = request.files['pdf']
        if file.filename == '':
            return jsonify({'success': False, 'error': 'Nome do arquivo vazio'})
        
        # Salvar arquivo temporariamente
        filename = f"{hash(file.filename)}_{file.filename}"
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        file.save(filepath)
        
        # Ler PDF
        reader = PdfReader(filepath)
        total_pages = len(reader.pages)
        
        # Extrair metadados
        metadata_info = ""
        if reader.metadata:
            info_parts = []
            if '/Title' in reader.metadata:
                info_parts.append(f"Título: {reader.metadata['/Title']}")
            if '/Author' in reader.metadata:
                info_parts.append(f"Autor: {reader.metadata['/Author']}")
            if '/Creator' in reader.metadata:
                info_parts.append(f"Criador: {reader.metadata['/Creator']}")
            metadata_info = " | ".join(info_parts)
        
        return jsonify({
            'success': True,
            'filename': filename,
            'original_filename': file.filename,
            'total_pages': total_pages,
            'metadata': metadata_info if metadata_info else f"Páginas: {total_pages}"
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/get_page')
def get_page():
    try:
        filename = request.args.get('filename')
        page_num = int(request.args.get('page', 1))
        
        if not filename:
            return jsonify({'success': False, 'error': 'Arquivo não especificado'})
        
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        
        if not os.path.exists(filepath):
            return jsonify({'success': False, 'error': 'Arquivo não encontrado'})
        
        reader = PdfReader(filepath)
        
        if page_num < 1 or page_num > len(reader.pages):
            return jsonify({'success': False, 'error': 'Página inválida'})
        
        page = reader.pages[page_num - 1]
        text = page.extract_text()
        
        return jsonify({
            'success': True,
            'text': text,
            'page': page_num
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

if __name__ == '__main__':
    print("=" * 50)
    print("📚 Leitor de PDF - Servidor Web")
    print("=" * 50)
    print("Acesse: http://localhost:5000")
    print("Pressione Ctrl+C para parar")
    print("=" * 50)
    app.run(debug=True, host='0.0.0.0', port=5000)
