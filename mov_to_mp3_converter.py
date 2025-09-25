#!/usr/bin/env python3
"""
Conversor de archivos MOV a MP3
Requiere tener instalado FFmpeg en el sistema
"""

import os
import sys
import subprocess
from pathlib import Path

class MOVtoMP3Converter:
    def __init__(self):
        self.check_ffmpeg()
    
    def check_ffmpeg(self):
        """Verifica si FFmpeg está instalado en el sistema"""
        try:
            subprocess.run(['ffmpeg', '-version'], 
                         stdout=subprocess.DEVNULL, 
                         stderr=subprocess.DEVNULL, 
                         check=True)
            print("✓ FFmpeg encontrado")
        except (subprocess.CalledProcessError, FileNotFoundError):
            print("❌ Error: FFmpeg no está instalado o no se encuentra en el PATH")
            print("Instala FFmpeg desde: https://ffmpeg.org/download.html")
            sys.exit(1)
    
    def convert_single_file(self, input_file, output_file=None, bitrate="192k"):
        """
        Convierte un archivo MOV individual a MP3
        
        Args:
            input_file (str): Ruta del archivo MOV de entrada
            output_file (str): Ruta del archivo MP3 de salida (opcional)
            bitrate (str): Calidad del audio (default: 192k)
        """
        input_path = Path(input_file)
        
        if not input_path.exists():
            print(f"❌ Error: El archivo {input_file} no existe")
            return False
        
        if not input_path.suffix.lower() == '.mov':
            print(f"❌ Error: {input_file} no es un archivo MOV")
            return False
        
        if output_file is None:
            output_file = input_path.with_suffix('.mp3')
        
        output_path = Path(output_file)
        
        print(f"🔄 Convirtiendo: {input_path.name} → {output_path.name}")
        
        try:
            # Comando FFmpeg para extraer audio y convertir a MP3
            cmd = [
                'ffmpeg',
                '-i', str(input_path),
                '-vn',  # Sin video
                '-acodec', 'libmp3lame',  # Codec MP3
                '-ab', bitrate,  # Bitrate
                '-ar', '44100',  # Frecuencia de muestreo
                '-y',  # Sobrescribir archivo si existe
                str(output_path)
            ]
            
            result = subprocess.run(cmd, 
                                  capture_output=True, 
                                  text=True, 
                                  check=True)
            
            print(f"✓ Conversión exitosa: {output_path}")
            return True
            
        except subprocess.CalledProcessError as e:
            print(f"❌ Error al convertir {input_file}:")
            print(f"   {e.stderr}")
            return False
    
    def convert_directory(self, directory, output_dir=None, bitrate="192k"):
        """
        Convierte todos los archivos MOV en un directorio
        
        Args:
            directory (str): Directorio con archivos MOV
            output_dir (str): Directorio de salida (opcional)
            bitrate (str): Calidad del audio (default: 192k)
        """
        dir_path = Path(directory)
        
        if not dir_path.exists() or not dir_path.is_dir():
            print(f"❌ Error: {directory} no es un directorio válido")
            return
        
        if output_dir:
            output_path = Path(output_dir)
            output_path.mkdir(exist_ok=True)
        else:
            output_path = dir_path
        
        mov_files = list(dir_path.glob('*.mov')) + list(dir_path.glob('*.MOV'))
        
        if not mov_files:
            print("❌ No se encontraron archivos MOV en el directorio")
            return
        
        print(f"📁 Encontrados {len(mov_files)} archivos MOV")
        successful = 0
        
        for mov_file in mov_files:
            output_file = output_path / f"{mov_file.stem}.mp3"
            if self.convert_single_file(mov_file, output_file, bitrate):
                successful += 1
        
        print(f"\n✅ Conversión completada: {successful}/{len(mov_files)} archivos")

def main():
    """Función principal con interfaz de línea de comandos"""
    converter = MOVtoMP3Converter()
    
    if len(sys.argv) < 2:
        print("Uso del programa:")
        print("  python mov_to_mp3.py <archivo.mov>                    # Convertir un archivo")
        print("  python mov_to_mp3.py <directorio>                     # Convertir directorio")
        print("  python mov_to_mp3.py <archivo.mov> <salida.mp3>       # Especificar salida")
        print("  python mov_to_mp3.py <directorio> <dir_salida>        # Directorio de salida")
        print("\nOpciones de calidad:")
        print("  Modifica la variable 'bitrate' en el código:")
        print("  - '128k' (calidad básica)")
        print("  - '192k' (calidad estándar)")
        print("  - '256k' (alta calidad)")
        print("  - '320k' (máxima calidad)")
        sys.exit(1)
    
    input_path = Path(sys.argv[1])
    
    # Determinar si es archivo o directorio
    if input_path.is_file():
        # Convertir archivo individual
        if len(sys.argv) > 2:
            output_file = sys.argv[2]
        else:
            output_file = None
        
        converter.convert_single_file(sys.argv[1], output_file)
        
    elif input_path.is_dir():
        # Convertir directorio
        if len(sys.argv) > 2:
            output_dir = sys.argv[2]
        else:
            output_dir = None
        
        converter.convert_directory(sys.argv[1], output_dir)
        
    else:
        print(f"❌ Error: {sys.argv[1]} no es un archivo o directorio válido")

if __name__ == "__main__":
    main()