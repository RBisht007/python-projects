import os
import qrcode


def generate_qr():
    print("\n--- Custom QR Code Generator ---")

    data = input("Enter text or URL: ").strip()

    if not data:
        print("Error: Text or URL cannot be empty!")
        return

    filename = input("Enter filename (without .png): ").strip()

    if not filename:
        filename = "default_qr"

    fill_color = input("Enter QR color [default: black]: ").strip() or "black"
    back_color = input("Enter background color [default: white]: ").strip() or "white"

    try:
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )

        qr.add_data(data)
        qr.make(fit=True)

        img = qr.make_image(
            fill_color=fill_color,
            back_color=back_color
        )

        os.makedirs("generated_qr", exist_ok=True)

        file_path = os.path.join("generated_qr", f"{filename}.png")
        img.save(file_path)

        print(f"\nSuccess! Saved at: {file_path}")

    except Exception as e:
        print(f"Something went wrong: {e}")


if __name__ == "__main__":
    generate_qr()