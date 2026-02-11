import os
import sys
import subprocess

# Self-bootstrapping block
script_dir = os.path.dirname(os.path.abspath(__file__))
os.chdir(script_dir)
venv_python = os.path.join(script_dir, ".venv", "Scripts", "python.exe")
if sys.executable.lower() != venv_python.lower() and os.path.exists(venv_python):
    subprocess.run([venv_python] + sys.argv)
    sys.exit()

import asyncio
import os
from playwright.async_api import async_playwright
from pypdf import PdfWriter

async def convert_html_to_vector_pdf(html_file_path, output_pdf):
    async with async_playwright() as p:
        # Launch browser in headless mode (pdf printing only works in headless)
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        
        # Open local HTML file
        abs_path = os.path.abspath(html_file_path)
        url = f"file:///{abs_path.replace(os.sep, '/')}"
        print(f"Opening: {url}")
        
        await page.goto(url)
        
        # Inject CSS to disable transitions and ensure background prints
        await page.add_style_tag(content="""
            * { 
                transition: none !important; 
                animation: none !important; 
                -webkit-print-color-adjust: exact !important;
                print-color-adjust: exact !important;
            }
            .slide { 
                transition: none !important; 
                transform: none !important;
            }
            @media print {
                body {
                    background: var(--bg-gradient) !important;
                }
            }
        """)
        
        # Give it a moment to load font/images
        await page.wait_for_timeout(2000)
        
        # Find total slides
        total_slides = await page.evaluate("totalSlides")
        print(f"Total slides found: {total_slides}")
        
        merger = PdfWriter()
        temp_pdfs = []
        
        # 16:9 Aspect Ratio in inches (roughly 1920x1080)
        # 11 inches wide -> 6.18 inches high
        width = "1920px"
        height = "1080px"

        for i in range(1, total_slides + 1):
            print(f"Printing slide {i} to PDF...")
            # Switch to slide
            await page.evaluate(f"updateSlide({i})")
            
            # Wait a tiny bit for any remaining JS logic
            await page.wait_for_timeout(200)
            
            temp_pdf_path = f"temp_slide_{i}.pdf"
            temp_pdfs.append(temp_pdf_path)
            
            # Print current page state to PDF
            await page.pdf(
                path=temp_pdf_path,
                width=width,
                height=height,
                print_background=True,
                display_header_footer=False,
                margin={"top": "0px", "right": "0px", "bottom": "0px", "left": "0px"}
            )
            
            # Append to the merger
            merger.append(temp_pdf_path)
            
        # Write final PDF
        print(f"Merging slides into {output_pdf}...")
        with open(output_pdf, "wb") as f:
            merger.write(f)
            
        merger.close()
        
        # Cleanup temp files
        for pdf in temp_pdfs:
            if os.path.exists(pdf):
                os.remove(pdf)
                
        await browser.close()
        print("Successfully created text-searchable (vector) PDF.")

if __name__ == "__main__":
    HTML_FILE = "index.html"
    OUTPUT_FILE = "presentation_vector.pdf"
    
    asyncio.run(convert_html_to_vector_pdf(HTML_FILE, OUTPUT_FILE))
