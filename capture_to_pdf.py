import asyncio
import os
from playwright.async_api import async_playwright
from PIL import Image

async def capture_slides_to_pdf(html_file_path, output_pdf):
    async with async_playwright() as p:
        # Launch browser
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page(viewport={"width": 1920, "height": 1080})
        
        # Open local HTML file
        abs_path = os.path.abspath(html_file_path)
        url = f"file:///{abs_path.replace(os.sep, '/')}"
        print(f"Opening: {url}")
        
        await page.goto(url)
        
        # Give it a moment to load font/images
        await page.wait_for_timeout(2000)
        
        # Find total slides
        total_slides = await page.evaluate("totalSlides")
        print(f"Total slides found: {total_slides}")
        
        temp_images = []
        
        for i in range(1, total_slides + 1):
            print(f"Capturing slide {i}...")
            # Switch to slide
            await page.evaluate(f"updateSlide({i})")
            
            # Wait for transition (CSS transition is 0.6s)
            await page.wait_for_timeout(1000)
            
            # Take screenshot of the slide region if possible, or full page
            # Based on CSS, .presentation-container is 100vw/100vh
            screenshot_path = f"temp_slide_{i}.png"
            await page.screenshot(path=screenshot_path)
            
            # Open with PIL
            img = Image.open(screenshot_path)
            if img.mode != 'RGB':
                img = img.convert('RGB')
            temp_images.append(img)
            
        # Save to PDF
        if temp_images:
            print(f"Saving {len(temp_images)} slides to {output_pdf}...")
            temp_images[0].save(
                output_pdf,
                "PDF",
                save_all=True,
                append_images=temp_images[1:],
                resolution=100.0
            )
            print("Successfully created PDF.")
        
        # Cleanup temp images
        for i in range(1, total_slides + 1):
            temp_path = f"temp_slide_{i}.png"
            if os.path.exists(temp_path):
                os.remove(temp_path)
                
        await browser.close()

if __name__ == "__main__":
    HTML_FILE = "index.html"
    OUTPUT_FILE = "presentation.pdf"
    
    asyncio.run(capture_slides_to_pdf(HTML_FILE, OUTPUT_FILE))
