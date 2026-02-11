from PIL import Image
import numpy as np

# Cargar imagen y convertir a blanco y negro
img = Image.open("xXx.png").convert("1")
img_array = np.array(img)

height, width = img_array.shape
tile_size = 16
tiles = []

# Extraer bloques 16x16
for y in range(0, height, tile_size):
    for x in range(0, width, tile_size):
        tile = img_array[y:y+tile_size, x:x+tile_size]
        if tile.shape == (tile_size, tile_size):
            tiles.append(tile.astype(int))

# Convertir a array NumPy final
tiles_np = np.array(tiles)

# Guardar como código Python copiable
with open("tiles_16x16_numpy.py", "w") as f:
    f.write("import numpy as np\n\n")
    f.write("tiles = np.array(\n")
    f.write(repr(tiles_np.tolist()))
    f.write("\n)\n")

print(f"Se encontraron {len(tiles_np)} imágenes de 16x16")
print("Archivo generado: tiles_16x16_numpy.py")