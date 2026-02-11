import os
from PIL import Image
import datetime

def extract_and_resize_to_pdf(input_folder, output_pdf_path):
    # Supported image formats
    supported_formats = ('.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.webp')
    
    # Get all image files with their creation times
    image_files = []
    for filename in os.listdir(input_folder):
        if filename.lower().endswith(supported_formats):
            filepath = os.path.join(input_folder, filename)
            creation_time = os.path.getctime(filepath)
            image_files.append((filepath, creation_time, filename))
    
    # Sort by creation time
    image_files.sort(key=lambda x: x[1])
    
    # Process each image and collect in a list
    processed_images = []
    
    for filepath, creation_time, filename in image_files:
        print(f"Processing: {filename}")
        
        # Open the image
        img = Image.open(filepath)
        
        # Extract the specified region
        # Coordinates: x, y, w, h
        x, y, w, h = 66, 147, 1537, 866
        cropped_img = img.crop((x, y, x+w, y+h))
        
        # Resize to 1920x1080 equivalent dimensions
        resized_img = cropped_img.resize((1920, 1080), Image.Resampling.LANCZOS)
        
        # Convert to RGB (required for PDF saving)
        if resized_img.mode != 'RGB':
            resized_img = resized_img.convert('RGB')
        
        processed_images.append(resized_img)
    
    if processed_images:
        # Save all images into a single PDF
        # The first image is saved, and others are appended
        processed_images[0].save(
            output_pdf_path, 
            save_all=True, 
            append_images=processed_images[1:]
        )
        print(f"Successfully created PDF: {output_pdf_path}")
    else:
        print("No images found to process.")

# Run the function
input_folder = r"D:\vscode\suspectur_web\slides"
output_pdf_path = r"D:\vscode\suspectur_web\slides2\output.pdf"

os.makedirs(os.path.dirname(output_pdf_path), exist_ok=True)
extract_and_resize_to_pdf(input_folder, output_pdf_path)