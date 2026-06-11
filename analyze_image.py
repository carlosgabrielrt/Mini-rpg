from PIL import Image
import os

img = Image.open(r"client/magos, guerreiros e arqueiros 02.png").convert("RGB")
W, H = img.size
data = img.load()

def is_white(r, g, b, thr=230):
    return r > thr and g > thr and b > thr

# Para cada linha y, contar pixels nao-brancos
print("y -> pixels_nao_brancos (amostrando a cada 5 linhas):")
for y in range(0, H, 5):
    count = sum(1 for x in range(W) if not is_white(*data[x, y]))
    bar = '#' * (count // 20)
    print(f"  y={y:4d}: {count:5d} |{bar}")
