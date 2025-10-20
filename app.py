from flask import Flask, request, jsonify, send_file, render_template
import os
import tempfile
import subprocess
import pretty_midi
import glob
import sys
import shutil
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

# Crear carpetas necesarias
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs('web_generated', exist_ok=True)

# Lista de instrumentos populares
INSTRUMENTS = [
    {'id': '0', 'name': 'Acoustic Grand Piano'},
    {'id': '25', 'name': 'Acoustic Guitar (nylon)'},
    {'id': '26', 'name': 'Acoustic Guitar (steel)'},
    {'id': '27', 'name': 'Electric Guitar (jazz)'},
    {'id': '28', 'name': 'Electric Guitar (clean)'},
    {'id': '29', 'name': 'Electric Guitar (muted)'},
    {'id': '30', 'name': 'Overdriven Guitar'},
    {'id': '31', 'name': 'Distortion Guitar'},
    {'id': '80', 'name': 'Lead 1 (square) - 8-bit'},
    {'id': '81', 'name': 'Lead 2 (sawtooth) - 8-bit'},
    {'id': '56', 'name': 'Trumpet'},
    {'id': '73', 'name': 'Flute'},
    {'id': '40', 'name': 'Violin'},
    {'id': '48', 'name': 'String Ensemble 1'},
    {'id': '52', 'name': 'Choir Aahs'}
]

def get_python_executable():
    """Obtiene la ruta al ejecutable de Python del entorno virtual"""
    possible_paths = [
        'midi_keras_env\\Scripts\\python.exe',
        'midi_keras_env/bin/python',
        sys.executable
    ]
    
    for path in possible_paths:
        if os.path.exists(path):
            return path
        abs_path = os.path.join(os.getcwd(), path)
        if os.path.exists(abs_path):
            return abs_path
    
    return sys.executable

def cleanup_old_files():
    """Limpiar archivos antiguos para evitar confusión"""
    web_generated_dir = 'web_generated'
    if os.path.exists(web_generated_dir):
        for file in os.listdir(web_generated_dir):
            if file.endswith('.mid'):
                os.remove(os.path.join(web_generated_dir, file))
        print("✅ Archivos antiguos limpiados")

@app.route('/')
def index():
    return render_template('index.html', instruments=INSTRUMENTS)

@app.route('/generate', methods=['POST'])
def generate_music():
    try:
        print("=== INICIANDO GENERACIÓN ===")
        
        # Limpiar archivos anteriores
        cleanup_old_files()
        
        # Obtener parámetros del formulario
        num_files = int(request.form.get('num_files', 3))
        instrument = request.form.get('instrument', '0')
        file_length = int(request.form.get('file_length', 500))
        
        print(f"Parámetros: {num_files} archivos, instrumento {instrument}, longitud {file_length}")
        
        # Manejar archivo subido (semilla)
        prime_file_path = None
        if 'prime_file' in request.files:
            file = request.files['prime_file']
            if file and file.filename != '' and file.filename.endswith(('.mid', '.midi')):
                filename = secure_filename(file.filename)
                prime_file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(prime_file_path)
                print(f"✅ Archivo semilla subido y guardado: {prime_file_path}")
            elif file and file.filename != '':
                print(f"❌ Archivo no válido: {file.filename}")

        # Obtener el ejecutable de Python correcto
        python_exe = get_python_executable()
        print(f"Usando Python: {python_exe}")
        
        # Construir comando para sample.py
        cmd = [
            python_exe, 'sample.py',
            '--num_files', str(num_files),
            '--midi_instrument', instrument,
            '--file_length', str(file_length),
            '--save_dir', 'web_generated',
            '--data_dir', 'data/midi'  # IMPORTANTE: data_dir siempre presente
        ]
        
        # Agregar prime file si se subió - CON RUTA ABSOLUTA
        if prime_file_path and os.path.exists(prime_file_path):
            absolute_path = os.path.abspath(prime_file_path)
            cmd.extend(['--prime_file', absolute_path])
            print(f"🎵 SEMILLA ACTIVA: {absolute_path}")
        else:
            print("ℹ️ Generando sin semilla (usando datos de entrenamiento)")
        
        print(f"Ejecutando comando: {' '.join(cmd)}")
        
        # Ejecutar generación
        result = subprocess.run(cmd, capture_output=True, text=True, cwd=os.getcwd(), timeout=120)
        
        print(f"Return code: {result.returncode}")
        if result.stderr:
            print(f"STDERR: {result.stderr}")
        if result.stdout:
            print(f"STDOUT: {result.stdout}")
        
        if result.returncode == 0:
            # Buscar archivos generados
            generated_dir = 'web_generated'
            
            if os.path.exists(generated_dir):
                midi_files = [f for f in os.listdir(generated_dir) if f.endswith('.mid')]
                print(f"🎵 Archivos MIDI generados: {len(midi_files)} de {num_files} solicitados")
                
                for i, midi_file in enumerate(midi_files):
                    print(f"  {i+1}. {midi_file}")
                
                if midi_files:
                    # Si solo hay un archivo, enviarlo directamente
                    if len(midi_files) == 1:
                        midi_path = os.path.join(generated_dir, midi_files[0])
                        return send_file(midi_path, as_attachment=True, download_name=midi_files[0])
                    
                    # Si hay múltiples, crear ZIP
                    import zipfile
                    zip_path = os.path.join(app.config['UPLOAD_FOLDER'], 'generated_music.zip')
                    
                    with zipfile.ZipFile(zip_path, 'w') as zipf:
                        for midi_file in midi_files:
                            file_path = os.path.join(generated_dir, midi_file)
                            zipf.write(file_path, midi_file)
                    
                    print(f"📦 ZIP creado con {len(midi_files)} archivos")
                    return send_file(zip_path, as_attachment=True, download_name='musica_generada.zip')
                else:
                    return jsonify({'error': 'Se ejecutó pero no se generaron archivos MIDI'}), 500
            else:
                return jsonify({'error': 'No se creó la carpeta de salida'}), 500
        else:
            error_msg = result.stderr if result.stderr else "Error desconocido al ejecutar sample.py"
            return jsonify({'error': f'Error al generar música: {error_msg}'}), 500
        
    except subprocess.TimeoutExpired:
        return jsonify({'error': 'Tiempo de espera agotado. La generación tomó demasiado tiempo.'}), 500
    except Exception as e:
        print(f"EXCEPCIÓN: {str(e)}")
        return jsonify({'error': f'Error interno: {str(e)}'}), 500

@app.route('/test_seed')
def test_seed():
    """Página de prueba para verificar la funcionalidad de semilla"""
    return '''
    <h1>Prueba de Semilla</h1>
    <form action="/generate" method="post" enctype="multipart/form-data">
        <input type="file" name="prime_file" accept=".mid,.midi"><br>
        <input type="number" name="num_files" value="1"><br>
        <input type="submit" value="Probar Semilla">
    </form>
    '''

if __name__ == '__main__':
    print("=== INICIANDO SERVIDOR ===")
    print("✅ Asegúrate de tener:")
    print("   - experiments/02/ con modelo entrenado")
    print("   - data/midi/ con archivos MIDI")
    print("   - sample.py funcionando")
    
    python_exe = get_python_executable()
    print(f"🔧 Python ejecutable: {python_exe}")
    
    # Verificar que sample.py existe
    if not os.path.exists('sample.py'):
        print("❌ ERROR: sample.py no encontrado")
    else:
        print("✅ sample.py encontrado")
    
    print("🌐 Servidor listo en http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)