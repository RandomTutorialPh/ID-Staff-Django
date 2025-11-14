import qrcode

# WiFi credentials
ssid = "FOR ID WIFI"
password = "11111111"
encryption = "WPA"  # or "WEP" or "" (empty for no password)

# WiFi QR code format
wifi_config = f"WIFI:T:{encryption};S:{ssid};P:{password};;"

# Generate QR code
qr = qrcode.make(wifi_config)

# Save as image
qr.save("wifi_qr.png")

print("QR code saved as 'wifi_qr.png'")
