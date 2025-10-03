from PIL import Image

# ---------------- Rail Fence Cipher ---------------- #
def rail_fence_encrypt(text, rails):
    if rails == 1:
        return text
    rail = [[] for _ in range(rails)]
    dir_down = False
    row = 0

    for ch in text:
        rail[row].append(ch)
        if row == 0 or row == rails - 1:
            dir_down = not dir_down
        row += 1 if dir_down else -1

    # Join row-wise
    return "".join("".join(r) for r in rail)


def rail_fence_decrypt(cipher, rails):
    if rails == 1:
        return cipher
    # Create matrix with placeholders
    n = len(cipher)
    rail = [["\n" for _ in range(n)] for _ in range(rails)]

    dir_down = None
    row, col = 0, 0

    # Mark positions
    for i in range(n):
        if row == 0:
            dir_down = True
        if row == rails - 1:
            dir_down = False
        rail[row][col] = "*"
        col += 1
        row += 1 if dir_down else -1

    # Fill characters
    index = 0
    for i in range(rails):
        for j in range(n):
            if rail[i][j] == "*" and index < n:
                rail[i][j] = cipher[index]
                index += 1

    # Read zigzag
    result = []
    row, col = 0, 0
    for i in range(n):
        if row == 0:
            dir_down = True
        if row == rails - 1:
            dir_down = False
        result.append(rail[row][col])
        col += 1
        row += 1 if dir_down else -1
    return "".join(result)


# ---------------- LSB Steganography ---------------- #
def text_to_bin(text):
    return ''.join(format(ord(ch), '08b') for ch in text)


def bin_to_text(binary):
    chars = [binary[i:i+8] for i in range(0, len(binary), 8)]
    return ''.join(chr(int(c, 2)) for c in chars if len(c) == 8)


def embed_in_lsb(image_path, ciphertext, output_path):

    img = Image.open(image_path)
    encoded = img.copy()
    width, height = img.size
    binary = text_to_bin(ciphertext + "###")  # ### marks end of msg

    data_index = 0
    for y in range(height):
        for x in range(width):
            if data_index >= len(binary):
                encoded.save(output_path)
                return
            r, g, b = img.getpixel((x, y))
            r = (r & ~1) | int(binary[data_index]) if data_index < len(binary) else r
            data_index += 1
            if data_index < len(binary):
                g = (g & ~1) | int(binary[data_index])
                data_index += 1
            if data_index < len(binary):
                b = (b & ~1) | int(binary[data_index])
                data_index += 1
            encoded.putpixel((x, y), (r, g, b))


def extract_from_lsb(image_path):
    img = Image.open(image_path)
    binary = ""
    for y in range(img.size[1]):
        for x in range(img.size[0]):
            r, g, b = img.getpixel((x, y))
            binary += str(r & 1)
            binary += str(g & 1)
            binary += str(b & 1)
    text = bin_to_text(binary)
    return text.split("###")[0]


# ---------------- Console Menu ---------------- #
def main():
    while True:
        print("\n--- Rail Fence + Stego Menu ---")
        print("1. Encrypt & Embed in Image")
        print("2. Extract & Decrypt from Image")
        print("3. Exit")
        choice = input("Enter choice: ")

        if choice == "1":
            msg = input("Enter message: ")
            rails = int(input("Enter number of rails: "))
            image_path = input("Enter image path (e.g., Logo.png): ")
            output_path = "stego.png"

            cipher = rail_fence_encrypt(msg, rails)
            embed_in_lsb(image_path, cipher, output_path)

            print(f"Original: {msg}")
            print(f"Cipher: {cipher}")
            print(f"Stego saved: {output_path}")

        elif choice == "2":
            stego_path = input("Enter stego image path (e.g., stego.png): ")
            rails = int(input("Enter number of rails for decryption: "))

            extracted = extract_from_lsb(stego_path)
            decrypted = rail_fence_decrypt(extracted, rails)

            print(f"Extracted Cipher: {extracted}")
            print(f"Decrypted Message: {decrypted}")

        elif choice == "3":
            break
        else:
            print("Invalid choice")


if __name__ == "__main__":
    main()
