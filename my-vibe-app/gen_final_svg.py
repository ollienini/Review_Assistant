import base64

def get_b64(svg_str):
    return "data:image/svg+xml;base64," + base64.b64encode(svg_str.encode("utf-8")).decode("utf-8")

# Solid black icons
cell = '<svg width="17" height="11" viewBox="0 0 17 11" xmlns="http://www.w3.org/2000/svg"><rect x="1" y="6" width="3" height="5" rx="1" fill="black"/><rect x="5.5" y="4" width="3" height="7" rx="1" fill="black"/><rect x="10" y="2" width="3" height="9" rx="1" fill="black"/><rect x="14.5" y="0" width="3" height="11" rx="1" fill="black"/></svg>'

wifi = '<svg width="16" height="11" viewBox="0 0 16 11" xmlns="http://www.w3.org/2000/svg"><path fill-rule="evenodd" clip-rule="evenodd" d="M15.33 3.5C15.33 3.5 12.33 0.5 8 0.5C3.67 0.5 0.67 3.5 0.67 3.5L8 11L15.33 3.5ZM2.54 5.41L8 10.99L13.46 5.41C13.46 5.41 11.45 3.17 8 3.17C4.55 3.17 2.54 5.41 2.54 5.41Z" fill="black"/><path d="M8 11L15.33 3.5C15.33 3.5 12.33 0.5 8 0.5C3.67 0.5 0.67 3.5 0.67 3.5L8 11Z" fill="black"/></svg>'

batt = '<svg width="25" height="12" viewBox="0 0 25 12" xmlns="http://www.w3.org/2000/svg"><rect x="0.5" y="0.5" width="21" height="10.33" rx="2.67" stroke="black" stroke-opacity="1" stroke-width="1" fill="none"/><rect x="2.5" y="2.5" width="17" height="6.33" rx="1.33" fill="black"/><path d="M23 4V7.33C23.61 7 24 6.39 24 5.67V5.67C24 4.95 23.61 4.33 23 4Z" fill="black"/></svg>'

print(f"CELL_B64:{get_b64(cell)}")
print(f"WIFI_B64:{get_b64(wifi)}")
print(f"BATT_B64:{get_b64(batt)}")
