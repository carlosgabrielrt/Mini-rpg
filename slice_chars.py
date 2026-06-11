from PIL import Image, ImageFilter
import os

img = Image.open(r"client/magos, guerreiros e arqueiros 02.png").convert("RGB")
W, H = img.size
print(f"Imagem: {W}x{H}")

# A imagem tem 3x3 mas as linhas divisórias não são exatamente iguais
# Vamos dividir manualmente e adicionar um corte de borda para evitar bleeding
cols, rows = 3, 3
cell_w = W // cols   # 512
cell_h = H // rows   # 341

# Margem de segurança nas bordas verticais para evitar pixels da linha adjacente
VERT_TRIM = 3  # pixels a cortar no topo E no fundo de cada célula

output_map = {
    (0, 0): ("mago-azul.png",               "Mago Azul"),
    (0, 1): ("mago-das-sombras.png",        "Mago das Sombras"),
    (0, 2): ("mago-sagrado.png",            "Maga Sagrada"),
    (1, 0): ("guerreiro-cavaleiro.png",     "Guerreiro Cavaleiro"),
    (1, 1): ("guerreiro-barbaro.png",       "Guerreiro Bárbaro"),
    (1, 2): ("guerreiro-cavaleiro-azul.png","Cavaleiro Sombrio"),
    (2, 0): ("arqueiro-elfo.png",           "Arqueiro Elfo"),
    (2, 1): ("arqueira-humana.png",         "Arqueira Roxa"),
    (2, 2): ("arqueiro-encapuzado.png",     "Arqueiro Encapuzado"),
}

output_dir = r"client/assets"
os.makedirs(output_dir, exist_ok=True)

def find_non_white_bbox(cell_img, threshold=230):
    """
    Encontra o bbox do conteúdo não-branco pixel por pixel.
    Ignora ruído: exige que a linha/coluna tenha ao menos 3 pixels não-brancos.
    """
    data = cell_img.load()
    cw, ch = cell_img.size
    
    def is_content(r, g, b):
        return not (r > threshold and g > threshold and b > threshold)
    
    # Linhas com conteúdo
    content_rows = []
    for y in range(ch):
        count = sum(1 for x in range(cw) if is_content(*data[x, y]))
        if count >= 3:
            content_rows.append(y)
    
    # Colunas com conteúdo
    content_cols = []
    for x in range(cw):
        count = sum(1 for y in range(ch) if is_content(*data[x, y]))
        if count >= 3:
            content_cols.append(x)
    
    if not content_rows or not content_cols:
        return None
    
    return (min(content_cols), min(content_rows), max(content_cols)+1, max(content_rows)+1)

def crop_centered_on_white(cell_img, out_w=512, out_h=640):
    """
    Detecta personagem em fundo branco, recorta com bbox robusto,
    e o centraliza horizontalmente. O personagem fica alinhado na base.
    """
    bbox = find_non_white_bbox(cell_img)
    print(f"    bbox robusto: {bbox}")
    
    if bbox is None:
        canvas = Image.new("RGB", (out_w, out_h), (255, 255, 255))
        canvas.paste(cell_img.resize((out_w, out_h), Image.LANCZOS), (0, 0))
        return canvas

    x1, y1, x2, y2 = bbox
    
    # Margem generosa ao redor do personagem
    pad = 12
    x1 = max(0, x1 - pad)
    y1 = max(0, y1 - pad)
    x2 = min(cell_img.width,  x2 + pad)
    y2 = min(cell_img.height, y2 + pad)
    
    char_crop = cell_img.crop((x1, y1, x2, y2))
    char_w, char_h = char_crop.size

    # Escala para caber no canvas mantendo proporção
    # Deixa uma margem de 5% nas bordas
    max_w = int(out_w * 0.95)
    max_h = int(out_h * 0.95)
    scale = min(max_w / char_w, max_h / char_h)
    new_w = int(char_w * scale)
    new_h = int(char_h * scale)
    char_resized = char_crop.resize((new_w, new_h), Image.LANCZOS)

    # Canvas branco
    canvas = Image.new("RGB", (out_w, out_h), (255, 255, 255))
    
    # Centraliza horizontalmente, alinha na base (com pequena margem inferior)
    paste_x = (out_w - new_w) // 2
    paste_y = out_h - new_h - 6  # 6px de margem na base
    paste_y = max(0, paste_y)
    canvas.paste(char_resized, (paste_x, paste_y))
    
    return canvas

print("\nFatiando personagens...")
for (row, col), (filename, label) in output_map.items():
    left   = col * cell_w
    top    = row * cell_h + VERT_TRIM      # corta a borda superior
    right  = left + cell_w
    bottom = top + cell_h - (VERT_TRIM*2)  # corta a borda inferior

    cell = img.crop((left, top, right, bottom))
    print(f"\n  [{row},{col}] {label}")

    result = crop_centered_on_white(cell, out_w=512, out_h=640)
    out_path = os.path.join(output_dir, filename)
    result.save(out_path, "PNG")
    print(f"    -> OK: {out_path}")

print("\nPronto! 9 personagens centralizados em client/assets/")
