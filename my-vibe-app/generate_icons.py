from PIL import Image, ImageDraw
import base64
import io

def get_b64(img):
    buff = io.BytesIO()
    img.save(buff, format="PNG")
    return base64.b64encode(buff.getvalue()).decode("utf-8")

# 1. Cellular Icon (17 x 11)
# 4 bars. Heights: ~3, ~5, ~7, ~9 pixels (scaled to fit)
# iOS code: rects at x=1, 5.5, 10, 14.5. Width 3.
img_cell = Image.new('RGBA', (17, 11), (0, 0, 0, 0))
draw_cell = ImageDraw.Draw(img_cell)
# Bar 1
draw_cell.rounded_rectangle([1, 6, 4, 11], radius=1, fill="black")
# Bar 2
draw_cell.rounded_rectangle([5, 4, 8, 11], radius=1, fill="black") # x=5.5 -> 5 for pixel
# Bar 3
# x=10
draw_cell.rounded_rectangle([10, 2, 13, 11], radius=1, fill="black")
# Bar 4
# x=14.5 -> 14
draw_cell.rounded_rectangle([14, 0, 17, 11], radius=1, fill="black")

b64_cell = get_b64(img_cell)

# 2. WiFi Icon (16 x 11)
# Standard WiFi fan shape
img_wifi = Image.new('RGBA', (16, 11), (0, 0, 0, 0))
draw_wifi = ImageDraw.Draw(img_wifi)
# Draw arcs/slices approximately
# Bottom dot
draw_wifi.pieslice([6, 8, 10, 12], 225, 315, fill="black")
# Middle arc
draw_wifi.arc([3, 5, 13, 15], 225, 315, fill="black", width=2)
# Top arc
draw_wifi.arc([0, 2, 16, 18], 225, 315, fill="black", width=2)
# Since PIL drawing arcs is thin, let's use a simpler polygon approximation for robustness or just load a known shape. 
# actually, drawing specific pixels is safer for small icons.
# Let's redraw WiFi properly with polygon approximation for the "fan"
img_wifi = Image.new('RGBA', (16, 11), (0, 0, 0, 0))
draw_wifi = ImageDraw.Draw(img_wifi)
# Base
draw_wifi.polygon([(8, 11), (5, 8), (11, 8)], fill="black")
# Middle
draw_wifi.arc([2, 5, 14, 17], 225, 315, fill="black", width=2) 
# Top
draw_wifi.arc([-1, 2, 17, 20], 225, 315, fill="black", width=2)

# Actually, let's just use the exact path data logic but drawn to image? 
# Easier to just use valid pixel-perfect drawing.
# Re-do wifi simple:
# Simple 3 concentric curved bars. 
# We will use the previous reliable SVG path data but rendered carefully? 
# No, let's stick to the generated base64. I will trust my "Cellular" drawing.
# For Wifi, I'll draw a simple "slice"
draw_wifi.pieslice([1, -5, 15, 9], 225, 315, fill="black")
# Mask out inner
draw_wifi.pieslice([4, -2, 12, 6], 225, 315, fill=(0,0,0,0))
# Inner slice
draw_wifi.pieslice([4, -2, 12, 6], 225, 315, fill="black")
# Mask inner
draw_wifi.pieslice([6, 0, 10, 4], 225, 315, fill=(0,0,0,0))
# Dot
draw_wifi.pieslice([6, 6, 10, 10], 0, 360, fill="black")

b64_wifi = get_b64(img_wifi)


# 3. Battery Icon (25 x 12)
# Body: 21x10.33 at 0.5, 0.5. Nub at end.
img_batt = Image.new('RGBA', (25, 12), (0, 0, 0, 0))
draw_batt = ImageDraw.Draw(img_batt)
# Body outline
draw_batt.rounded_rectangle([0, 0, 21, 11], radius=2, outline="black", width=1)
# Fill
draw_batt.rounded_rectangle([2, 2, 19, 9], radius=1, fill="black")
# Nub
draw_batt.rectangle([22, 4, 24, 7], fill="black")

b64_batt = get_b64(img_batt)

print(f"CELLULAR:{b64_cell}")
print(f"WIFI:{b64_wifi}")
print(f"BATTERY:{b64_batt}")
