import qrcode
import re
from PIL import Image, ImageDraw, ImageFont
from io import BytesIO
import os
from config import ESCROW_UPI, QR_BG_PATH

def generate_qr(amount):
    upi_string = f"upi://pay?pa={ESCROW_UPI}&pn=VENOMXESCROW&am={amount}&cu=INR"
    
    qr = qrcode.QRCode(box_size=4, border=1)
    qr.add_data(upi_string)
    qr.make(fit=True)
    qr_img = qr.make_image(fill_color="black", back_color="white")
    qr_pil = qr_img.convert("RGB")
    qr_resized = qr_pil.resize((150, 150))
    
    # Background image
    if QR_BG_PATH and os.path.exists(QR_BG_PATH):
        bg = Image.open(QR_BG_PATH).resize((400, 400))
    else:
        bg = Image.new("RGB", (400, 400), "white")
    
    # Paste QR in center
    bg.paste(qr_resized, ((400 - 150)//2, (400 - 150)//2 - 20))
    
    draw = ImageDraw.Draw(bg)
    try:
        font = ImageFont.truetype("arial.ttf", 24)
    except:
        font = ImageFont.load_default()
    
    # Amount text
    amount_text = f"₹{amount}"
    bbox = draw.textbbox((0,0), amount_text, font=font)
    text_w = bbox[2] - bbox[0]
    draw.text(((400 - text_w)//2, (400 - 150)//2 + 140), amount_text, fill="#9b59b6", font=font)
    
    img_bytes = BytesIO()
    bg.save(img_bytes, format="PNG")
    img_bytes.seek(0)
    return img_bytes

def get_stylish_text(text):
    """Convert normal text to stylish bold text (Mathematical Bold)"""
    stylish_map = {
        'A': '𝐀', 'B': '𝐁', 'C': '𝐂', 'D': '𝐃', 'E': '𝐄', 'F': '𝐅', 'G': '𝐆',
        'H': '𝐇', 'I': '𝐈', 'J': '𝐉', 'K': '𝐊', 'L': '𝐋', 'M': '𝐌', 'N': '𝐍',
        'O': '𝐎', 'P': '𝐏', 'Q': '𝐐', 'R': '𝐑', 'S': '𝐒', 'T': '𝐓', 'U': '𝐔',
        'V': '𝐕', 'W': '𝐖', 'X': '𝐗', 'Y': '𝐘', 'Z': '𝐙',
        'a': '𝐚', 'b': '𝐛', 'c': '𝐜', 'd': '𝐝', 'e': '𝐞', 'f': '𝐟', 'g': '𝐠',
        'h': '𝐡', 'i': '𝐢', 'j': '𝐣', 'k': '𝐤', 'l': '𝐥', 'm': '𝐦', 'n': '𝐧',
        'o': '𝐨', 'p': '𝐩', 'q': '𝐪', 'r': '𝐫', 's': '𝐬', 't': '𝐭', 'u': '𝐮',
        'v': '𝐯', 'w': '𝐰', 'x': '𝐱', 'y': '𝐲', 'z': '𝐳',
        '0': '𝟎', '1': '𝟏', '2': '𝟐', '3': '𝟑', '4': '𝟒', '5': '𝟓', 
        '6': '𝟔', '7': '𝟕', '8': '𝟖', '9': '𝟗'
    }
    return ''.join(stylish_map.get(c, c) for c in text)

def format_amount(amount):
    return f"₹{amount:,}".replace(",", ",")

def extract_form_data(text):
    """Extract deal form data from message"""
    patterns = {
        'amount': r'DEAL AMOUNT\s*:-\s*([0-9]+)',
        'buyer': r'BUYERS\s*:-\s*@?(\w+)',
        'seller': r'SELLER\s*:-\s*@?(\w+)',
        'deal_details': r'DEAL DETAIL\s*:-\s*(.+?)(?=\n\w+\s*:-|\n\n|$)',
        'condition': r'CONDITION\s*:-\s*(.+?)(?=\n\w+\s*:-|\n\n|$)',
        'escrow_till': r'ESCROW TILL\s*:-\s*(.+?)(?=\n|$)'
    }
    
    result = {}
    for key, pattern in patterns.items():
        match = re.search(pattern, text, re.DOTALL | re.IGNORECASE)
        result[key] = match.group(1).strip() if match else None
    
    return result

def validate_form(data):
    """Check if all form fields are filled"""
    required = ['amount', 'buyer', 'seller', 'deal_details', 'condition', 'escrow_till']
    for field in required:
        if not data.get(field):
            return False, field
    return True, None