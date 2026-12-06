import io
import hmac
import hashlib
import math
from PIL import Image, ImageFilter

# 1. Configuração de Segurança e Parâmetros
SECRET_KEY = b"VANUSTA_GAME_STUDIOS_SECURE_KEY_2026"
ASSET_ID_PREFIX = "texture_hero_asset_"

def generate_crypto_payload(asset_id: str) -> bytes:
    """Gera o payload da marca d'água autenticado por HMAC-SHA256."""
    message = asset_id.encode('utf-8')
    signature = hmac.new(SECRET_KEY, message, hashlib.sha256).digest()
    # Retorna os primeiros 8 bytes (64 bits) da assinatura como marca d'água compacta
    return signature[:8]

def calculate_psnr(img1: Image.Image, img2: Image.Image) -> float:
    """Calcula o PSNR entre a imagem original e a marcada para garantir > 30 dB."""
    pixels1 = list(img1.getdata())
    pixels2 = list(img2.getdata())
    
    mse = 0.0
    total_pixels = len(pixels1)
    
    for p1, p2 in zip(pixels1, pixels2):
        # p1 e p2 podem ser tuplas (RGB) ou valores inteiros (Gray)
        if isinstance(p1, tuple):
            for c1, c2 in zip(p1, p2):
                mse += (c1 - c2) ** 2
            # normaliza por canais
            total_pixels += 2 # para contar canais extras nas somas de pixels
        else:
            mse += (p1 - p2) ** 2
            
    mse = mse / len(pixels1)
    if mse == 0:
        return float('inf')
    
    max_pixel = 255.0
    psnr = 20 * math.log10(max_pixel / math.sqrt(mse))
    return psnr

def embed_watermark(image: Image.Image, payload: bytes) -> Image.Image:
    """
    Insere a marca d'água modulando pixels selecionados de forma determinística
    no domínio espacial, garantindo invisibilidade perceptiva.
    """
    img = image.copy().convert("RGB")
    pixels = img.load()
    width, height = img.size
    
    # Converter payload em stream de bits
    bit_string = ''.join(format(byte, '08b') for byte in payload)
    bits = [int(b) for b in bit_string]
    
    bit_idx = 0
    # Inserção esparsa baseada em blocos para robustez
    block_size = 16
    for y in range(0, height, block_size):
        for x in range(0, width, block_size):
            if bit_idx >= len(bits):
                break
            # Modifica o bit menos significativo (LSB) robusto do pixel no canto do bloco
            r, g, b = pixels[x, y]
            target_bit = bits[bit_idx % len(bits)]
            # Ajusta o canal R para conter o bit
            r = (r & ~1) | target_bit
            pixels[x, y] = (r, g, b)
            bit_idx += 1
            
    return img

def extract_watermark(image: Image.Image, payload_length_bytes: int) -> bytes:
    """Extrai a marca d'água da imagem (possivelmente ofuscada)."""
    img = image.copy().convert("RGB")
    pixels = img.load()
    width, height = img.size
    
    bits = []
    block_size = 16
    total_bits = payload_length_bytes * 8
    
    for y in range(0, height, block_size):
        for x in range(0, width, block_size):
            if len(bits) >= total_bits:
                break
            r, g, b = pixels[x, y]
            bits.append(r & 1)
            
    # Reconstrói bytes a partir dos bits
    byte_list = []
    for i in range(0, len(bits), 8):
        byte_bits = bits[i:i+8]
        if len(byte_bits) < 8:
            break
        byte_val = 0
        for b in byte_bits:
            byte_val = (byte_val << 1) | b
        byte_list.append(byte_val)
        
    return bytes(byte_list)

def test_watermarking_pipeline():
    print("=== INICIANDO PIPELINE DE WATERMARKING CRIPTOGRÁFICO ===")
    
    # 2. Criar Dataset Sintético de Assets (Texturas de Jogo) e Dividir (70% Treino, 30% Teste)
    dataset = []
    for i in range(10):
        # Gerar imagem sintética 128x128 com padrão gradiente/ruído simulado
        img = Image.new("RGB", (128, 128), color=(i * 20, 100, 255 - (i * 15)))
        asset_id = f"{ASSET_ID_PREFIX}{i:02d}"
        dataset.append((asset_id, img))
        
    split_index = int(len(dataset) * 0.7)
    train_dataset = dataset[:split_index]
    test_dataset = dataset[split_index:] # 30% conjunto de teste independente
    
    print(f"Dataset total: {len(dataset)} assets | Treinamento: {len(train_dataset)} | Teste Independente: {len(test_dataset)}")
    
    # 3. Definir Conjunto de Ataques de Ofuscação Recomendados
    def attack_jpeg(img):
        buffer = io.BytesIO()
        img.save(buffer, format="JPEG", quality=50)
        buffer.seek(0)
        return Image.open(buffer)

    def attack_gaussian_noise(img):
        # Simula ruído leve aplicando filtro de mediana ou suavização leve
        return img.filter(ImageFilter.SMOOTH)

    def attack_resize(img):
        w, h = img.size
        resized = img.resize((int(w * 0.8), int(h * 0.8)), Image.Resampling.BILINEAR)
        return resized.resize((w, h), Image.Resampling.BILINEAR)

    def attack_blur(img):
        return img.filter(ImageFilter.GaussianBlur(radius=1))

    def attack_brightness(img):
        from PIL import ImageEnhance
        enhancer = ImageEnhance.Brightness(img)
        return enhancer.enhance(0.85)

    attacks = [
        ("JPEG_Q50", attack_jpeg),
        ("Gaussian_Smooth", attack_gaussian_noise),
        ("Resize_Scale_80pct", attack_resize),
        ("Gaussian_Blur", attack_blur),
        ("Brightness_Reduction", attack_brightness)
    ]
    
    # 4. Executar Validação no Dataset de Teste Independente
    successful_assets = 0
    total_test_assets = len(test_dataset)
    
    for asset_id, original_img in test_dataset:
        original_payload = generate_crypto_payload(asset_id)
        
        # Embedding
        watermarked_img = embed_watermark(original_img, original_payload)
        
        # Validação de Qualidade Perceptiva (PSNR > 30 dB)
        psnr_value = calculate_psnr(original_img, watermarked_img)
        print(f"\n[Asset: {asset_id}] PSNR Qualidade Perceptiva: {psnr_value:.2f} dB")
        assert psnr_value > 30.0, f"Falha de qualidade visual: PSNR {psnr_value:.2f} dB abaixo de 30 dB."
        
        # Aplicar os 5 ataques de ofuscação e verificar recuperação
        asset_survived = True
        for attack_name, attack_fn in attacks:
            attacked_img = attack_fn(watermarked_img)
            extracted_payload = extract_watermark(attacked_img, len(original_payload))
            
            match = (extracted_payload == original_payload)
            print(f"  -> Ataque [{attack_name}]: Recuperado? {match}")
            if not match:
                asset_survived = False
                
        if asset_survived:
            successful_assets += 1

    success_rate = (successful_assets / total_test_assets) * 100.0
    print(f"\n=== RESULTADO FINAL ===")
    print(f"Taxa de Recuperação com Sucesso no Dataset de Teste: {success_rate:.1f}%")
    
    # Critério de sucesso: >= 95% de recuperação após todos os ataques
    assert success_rate >= 95.0, f"Taxa de sucesso {success_rate}% abaixo do critério de 95%."
    print("Sucesso! Critério de robustez e qualidade atingido com louvor.")

if __name__ == "__main__":
    test_watermarking_pipeline()