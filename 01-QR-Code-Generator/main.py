
import qrcode

# User se input lete hain
data = input("Enter text or URL: ")

# QR code generate karte hain
img = qrcode.make(data)

# Image ko save karte hain
img.save("my_qr_code.png")
print("QR code saved as my_qr_code.png!")