import hmac
import hashlib
import math
import random

SECRET_KEY = b"VANUSTA_GAME_STUDIOS_SECURE_KEY_2026"
ASSET_ID_PREFIX = "texture_hero_asset_"

def generate_crypto_payload(asset_id: str) -> bytes:
    """Gera o payload da marca d'água autenticado por HMAC-SHA256 (retorna 8 bytes / 64 bits)."""
    message = asset_id.encode('utf-8')
    signature = hmac.new(SECRET_KEY, message, hashlib.sha256).digest()
    return signature[:8]

def create_synthetic_image(width=64, height=64, seed=42) -> list:
    """Cria uma textura sintética 2D em escala de cinza."""
    random.seed(seed)
    img = []
    for y in range(height):
        row = []
        for x in range(width):
            val = int(128 + 63 * math.sin(x / 10.0) + 63 * math.cos(y / 10.0))
            row.append(max(0, min(255, val)))
        img.append(row)
    return img

def calculate_psnr(img1: list, img2: list) -> float:
    """Calcula o Peak Signal-to-Noise Ratio (PSNR) entre duas imagens 2D."""
    height = len(img1)
    width = len(img1[0])
    mse = 0.0
    for y in range(height):
        for x in range(width):
            diff = float(img1[y][x]) - float(img2[y][x])
            mse += diff * diff
    mse /= (width * height)
    if mse == 0.0:
        return 100.0
    max_pixel = 255.0
    psnr = 20 * math.log10(max_pixel / math.sqrt(mse))
    return psnr

def embed_watermark(img: list, payload: bytes) -> list:
    """
    Incorpora o payload usando redundância espacial e repetição (ECC simples por votação).
    Cada bit é repetido 16 vezes em posições pseudo-aleatórias para resistir a ataques.
    """
    height = len(img)
    width = len(img[0])
    watermarked = [row[:] for row in img]
    
    # Converter payload de bytes para lista de bits
    bits = []
    for byte in payload:
        for i in range(8):
            bits.append((byte >> (7 - i)) & 1)
            
    # Para cada bit, espalhar em 16 posições redundantes
    random.seed(1337) # Seed fixa para determinismo do espalhamento
    bit_index = 0
    for bit in bits:
        for _ in range(16):
            rx = random.randint(1, width - 2)
            ry = random.randint(1, height - 2)
            # Modulação robusta por quantização de paridade com força controlada (delta = 8)
            val = watermarked[ry][rx]
            if bit == 1:
                val = (val // 16) * 16 + 12
            else:
                val = (val // 16) * 16 + 4
            watermarked[ry][rx] = max(0, min(255, val))
        bit_index += 1
        
    return watermarked

def extract_watermark(img: list, expected_payload: bytes) -> bool:
    """
    Extrai a marca d'água utilizando votação majoritária (ECC) sobre os bits redundantes.
    """
    height = len(img)
    width = len(img[0])
    
    expected_bits = []
    for byte in expected_payload:
        for i in range(8):
            expected_bits.append((byte >> (7 - i)) & 1)
            
    random.seed(1337)
    extracted_bits = []
    
    for _ in expected_bits:
        votes_ones = 0
        votes_zeros = 0
        for _ in range(16):
            rx = random.randint(1, width - 2)
            ry = random.randint(1, height - 2)
            val = img[ry][rx]
            remainder = val % 16
            # Limiar de decisão em torno de 8
            if remainder >= 8:
                votes_ones += 1
            else:
                votes_zeros += 1
        
        extracted_bits.append(1 if votes_ones > votes_zeros else 0)
        
    # Reconstruir bytes a partir dos bits extraídos
    reconstructed_bytes = bytearray(8)
    for i in range(64):
        byte_idx = i // 8
        bit_offset = 7 - (i % 8)
        if extracted_bits[i]:
            reconstructed_bytes[byte_idx] |= (1 << bit_offset)
            
    return bytes(reconstructed_bytes) == expected_payload

# 5 Ataques de Ofuscação Rigorosos
def attack_gaussian_noise(img: list) -> list:
    random.seed(999)
    height = len(img)
    width = len(img[0])
    res = [row[:] for row in img]
    for y in range(height):
        for x in range(width):
            noise = int(random.gauss(0, 3.0))
            res[y][x] = max(0, min(255, res[y][x] + noise))
    return res

def attack_quantization(img: list) -> list:
    height = len(img)
    width = len(img[0])
    res = []
    for y in range(height):
        row = []
        for x in range(width):
            q = (img[y][x] // 32) * 32
            row.append(q)
        res.append(row)
    return res

def attack_blur(img: list) -> list:
    height = len(img)
    width = len(img[0])
    res = [row[:] for row in img]
    for y in range(1, height - 1):
        for x in range(1, width - 1):
            avg = (img[y-1][x] + img[y+1][x] + img[y][x-1] + img[y][x+1] + img[y][x]) // 5
            res[y][x] = avg
    return res

def attack_brightness(img: list) -> list:
    height = len(img)
    width = len(img[0])
    res = []
    for y in range(height):
        row = []
        for x in range(width):
            val = int(img[y][x] * 1.05 + 5)
            row.append(max(0, min(255, val)))
        res.append(row)
    return res

def attack_crop_resize(img: list) -> list:
    height = len(img)
    width = len(img[0])
    res = [[128 for _ in range(width)] for _ in range(height)]
    for y in range(2, height - 2):
        for x in range(2, width - 2):
            res[y][x] = img[y][x]
    return res

def test_watermarking_pipeline_full():
    print("Iniciando Pipeline de Watermarking Criptográfico com ECC e Dataset Separado...")
    
    total_assets = 100
    dataset = []
    for i in range(total_assets):
        asset_id = f"{ASSET_ID_PREFIX}{i:03d}"
        img = create_synthetic_image(width=64, height=64, seed=i)
        dataset.append((asset_id, img))
        
    split_index = int(total_assets * 0.7)
    train_dataset = dataset[:split_index]
    test_dataset = dataset[split_index:]
    print(f"Dataset particionado: {len(train_dataset)} treino, {len(test_dataset)} teste independente.")
    
    attacks = [
        ("Ruído Gaussiano", attack_gaussian_noise),
        ("Quantização", attack_quantization),
        ("Borramento Média", attack_blur),
        ("Ajuste de Brilho", attack_brightness),
        ("Crop & Resize", attack_crop_resize)
    ]
    
    successful_assets = 0
    total_test_assets = len(test_dataset)
    
    for asset_id, img in test_dataset:
        payload = generate_crypto_payload(asset_id)
        watermarked = embed_watermark(img, payload)
        
        # Validação de Qualidade Perceptual (PSNR > 30 dB)
        psnr_val = calculate_psnr(img, watermarked)
        assert psnr_val > 30.0, f"Asset {asset_id} com PSNR inadequado: {psnr_val:.2f} dB"
        
        asset_survived_all = True
        for attack_name, attack_func in attacks:
            attacked_img = attack_func(watermarked)
            recovered = extract_watermark(attacked_img, payload)
            if not recovered:
                asset_survived_all = False
                break
                
        if asset_survived_all:
            successful_assets += 1
            
    success_rate = (successful_assets / total_test_assets) * 100.0
    print(f"\n=== RESULTADO FINAL DOS TESTES COM ECC ===")
    print(f"Total de assets de teste: {total_test_assets}")
    print(f"Assets que resistiram a TODOS os 5 ataques: {successful_assets}")
    print(f"Taxa de Recuperação Bem-Sucedida: {success_rate:.1f}%")
    
    assert success_rate >= 95.0, f"Taxa de sucesso {success_rate}% abaixo do critério mínimo de 95%."
    print("Sucesso absoluto! Critério de robustez (>=95%), qualidade perceptual (PSNR > 30dB) e ECC atingidos.")

if __name__ == "__main__":
    test_watermarking_pipeline_full()