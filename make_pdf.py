import os
from PIL import Image

def images_to_pdf(input_folder, output_pdf):
    """
    Converts images in the input_folder to a single PDF at original resolution.
    Sorted numerically/alphabetically.
    """
    # Supported image formats
    extensions = ('.png', '.jpg', '.jpeg', '.bmp', '.tiff')
    
    # Get and sort image files
    files = [f for f in os.listdir(input_folder) if f.lower().endswith(extensions)]
    
    # Sort files (specifically handling slide_001.png etc. correctly)
    files.sort()
    
    if not files:
        print(f"No images found in {input_folder}")
        return

    print(f"Found {len(files)} images. Converting...")

    image_list = []
    
    for filename in files:
        path = os.path.join(input_folder, filename)
        img = Image.open(path)
        
        # Convert to RGB as PDF doesn't support RGBA/P in many viewers
        if img.mode != 'RGB':
            img = img.convert('RGB')
            
        image_list.append(img)
        print(f" - Added: {filename} ({img.width}x{img.height})")

    # Save the images into a single PDF
    if image_list:
        # Save the first image and append the rest
        image_list[0].save(
            output_pdf,
            "PDF",
            save_all=True,
            append_images=image_list[1:],
            resolution=100.0  # Optional: set a default DPI or keep as is
        )
        print("-" * 30)
        print(f"Successfully created PDF: {output_pdf}")
        print(f"Total pages: {len(image_list)}")
    else:
        print("No images were processed.")

if __name__ == "__main__":
    SOURCE = "pyslides/upscayl_png_upscayl-standard-4x_5x"
    OUTPUT = "slides_original.pdf"
    
    if os.path.exists(SOURCE):
        images_to_pdf(SOURCE, OUTPUT)
    else:
        print(f"Error: Folder '{SOURCE}' not found.")
