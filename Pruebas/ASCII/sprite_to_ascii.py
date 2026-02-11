#!/usr/bin/env python3
"""
Convertidor de sprites 16x16 a matrices binarias ASCII
Lee una imagen de sprites y genera un archivo Python con las matrices.
"""

from PIL import Image
import numpy as np
import sys
import os

def load_sprite_sheet(image_path, sprite_size=16):
    """
    Carga una imagen de sprites y la convierte en una matriz de sprites binarios.
    
    Args:
        image_path: Ruta a la imagen PNG
        sprite_size: Tamaño de cada sprite (por defecto 16x16)
    
    Returns:
        Lista de matrices numpy (sprites) en formato binario (0 o 1)
    """
    try:
        # Cargar la imagen
        img = Image.open(image_path)
        
        # Convertir a escala de grises si no lo está
        if img.mode != 'L':
            img = img.convert('L')
        
        # Convertir a array numpy
        img_array = np.array(img)
        
        # Obtener dimensiones
        height, width = img_array.shape
        
        # Calcular número de sprites en horizontal y vertical
        sprites_x = width // sprite_size
        sprites_y = height // sprite_size
        
        print(f"Imagen: {width}x{height} pixels")
        print(f"Sprites detectados: {sprites_x}x{sprites_y} ({sprites_x * sprites_y} total)")
        print(f"Tamaño de sprite: {sprite_size}x{sprite_size}")
        
        # Lista para almacenar los sprites
        sprites = []
        
        # Extraer cada sprite
        for row in range(sprites_y):
            for col in range(sprites_x):
                # Calcular coordenadas del sprite
                y_start = row * sprite_size
                y_end = y_start + sprite_size
                x_start = col * sprite_size
                x_end = x_start + sprite_size
                
                # Extraer el sprite
                sprite = img_array[y_start:y_end, x_start:x_end]
                
                # Convertir a binario (0 = negro, 1 = blanco)
                # Umbral: valores < 128 se consideran negros (0), >= 128 blancos (1)
                binary_sprite = (sprite >= 128).astype(int)
                
                sprites.append(binary_sprite)
        
        return sprites, sprites_x, sprites_y
    
    except FileNotFoundError:
        print(f"Error: No se encontró el archivo '{image_path}'")
        sys.exit(1)
    except Exception as e:
        print(f"Error al procesar la imagen: {e}")
        sys.exit(1)

def generate_ascii_file(sprites, sprites_x, sprites_y, output_path='ASCII.py'):
    """
    Genera un archivo Python con las matrices de sprites.
    
    Args:
        sprites: Lista de matrices numpy con los sprites
        sprites_x: Número de sprites en horizontal
        sprites_y: Número de sprites en vertical
        output_path: Ruta del archivo de salida
    """
    with open(output_path, 'w', encoding='utf-8') as f:
        # Escribir encabezado
        f.write('"""\n')
        f.write('Sprites generados automáticamente\n')
        f.write(f'Total de sprites: {len(sprites)}\n')
        f.write(f'Disposición: {sprites_x}x{sprites_y}\n')
        f.write(f'Tamaño de cada sprite: 16x16\n')
        f.write('"""\n\n')
        
        f.write('import numpy as np\n\n')
        
        # Escribir cada sprite individual
        for idx, sprite in enumerate(sprites):
            f.write(f'# Sprite {idx} (fila {idx // sprites_x}, columna {idx % sprites_x})\n')
            f.write(f'sprite_{idx} = np.array([\n')
            
            for row in sprite:
                f.write('    [')
                f.write(', '.join(str(pixel) for pixel in row))
                f.write('],\n')
            
            f.write('])\n\n')
        
        # Crear lista de todos los sprites
        f.write('# Lista con todos los sprites\n')
        f.write('all_sprites = [\n')
        for idx in range(len(sprites)):
            f.write(f'    sprite_{idx},\n')
        f.write(']\n\n')
        
        # Crear matriz mayor que organiza los sprites según su posición original
        f.write(f'# Matriz de sprites organizada ({sprites_y}x{sprites_x})\n')
        f.write('sprite_sheet = [\n')
        for row in range(sprites_y):
            f.write('    [')
            sprite_indices = [row * sprites_x + col for col in range(sprites_x)]
            f.write(', '.join(f'sprite_{idx}' for idx in sprite_indices))
            f.write('],\n')
        f.write(']\n\n')
        
        # Agregar funciones útiles
        f.write('# Función para acceder a un sprite por coordenadas\n')
        f.write('def get_sprite(row, col):\n')
        f.write('    """Obtiene un sprite por su posición (fila, columna)"""\n')
        f.write('    return sprite_sheet[row][col]\n\n')
        
        f.write('# Función para visualizar un sprite en consola\n')
        f.write('def print_sprite(sprite, char_black="█", char_white=" "):\n')
        f.write('    """Imprime un sprite en la consola"""\n')
        f.write('    for row in sprite:\n')
        f.write('        for pixel in row:\n')
        f.write('            print(char_black if pixel == 0 else char_white, end="")\n')
        f.write('        print()\n')

def main():
    """Función principal"""
    # Obtener la carpeta donde está este script
    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Configuración
    image_filename = 'xXx.png'  # Cambia esto si tu archivo tiene otro nombre
    output_filename = 'ASCII.py'
    
    # Rutas completas
    image_path = os.path.join(script_dir, image_filename)
    output_path = os.path.join(script_dir, output_filename)
    
    sprite_size = 16
    
    print("=" * 50)
    print("Convertidor de Sprites a Matrices ASCII")
    print("=" * 50)
    print(f"Buscando imagen en: {image_path}")
    print()
    
    # Verificar que el archivo existe
    if not os.path.exists(image_path):
        print(f"❌ Error: No se encontró el archivo '{image_filename}'")
        print(f"   Ruta buscada: {image_path}")
        print(f"\nAsegúrate de que el archivo está en la misma carpeta que este script.")
        sys.exit(1)
    
    # Cargar y procesar sprites
    sprites, sprites_x, sprites_y = load_sprite_sheet(image_path, sprite_size)
    
    # Generar archivo de salida
    print(f"\nGenerando archivo '{output_filename}'...")
    generate_ascii_file(sprites, sprites_x, sprites_y, output_path)
    
    print(f"✓ Archivo generado exitosamente: {output_path}")
    print(f"✓ Total de sprites procesados: {len(sprites)}")
    print()
    print("Puedes importar los sprites en tu código con:")
    print(f"  from ASCII import all_sprites, sprite_sheet, get_sprite")

if __name__ == '__main__':
    main()