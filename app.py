import os
import sys
import asyncio
import subprocess
import uuid
from flask import Flask, render_template, request, send_file, Response
from playwright.async_api import async_playwright
from pypdf import PdfWriter

# Self-bootstrapping block
script_dir = os.path.dirname(os.path.abspath(__file__))
os.chdir(script_dir)
venv_python = os.path.join(script_dir, ".venv", "Scripts", "python.exe")
if sys.executable.lower() != venv_python.lower() and os.path.exists(venv_python):
    subprocess.run([venv_python] + sys.argv)
    sys.exit()

app = Flask(__name__, template_folder='.', static_folder='.', static_url_path='')

# PDF Generation Logic (adapted from make_real_pdf.py)
async def generate_pdf_from_html(html_content, output_pdf):
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        
        # Set the content directly
        await page.set_content(html_content)
        
        # Inject necessary styles for printing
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
                display: block !important;
            }
        """)
        
        # Wait for resources
        await page.wait_for_timeout(2000)
        
        # Get total slides
        total_slides = await page.evaluate("document.querySelectorAll('.slide').length")
        
        merger = PdfWriter()
        temp_files = []
        
        width = "1920px"
        height = "1080px"

        for i in range(1, total_slides + 1):
            temp_pdf = f"temp_{uuid.uuid4()}_{i}.pdf"
            temp_files.append(temp_pdf)
            
            # Show ONLY the current slide for printing
            await page.evaluate(f"""
                document.querySelectorAll('.slide').forEach((s, idx) => {{
                    s.style.display = (idx + 1 === {i}) ? 'block' : 'none';
                }});
            """)
            
            await page.pdf(
                path=temp_pdf,
                width=width,
                height=height,
                print_background=True,
                display_header_footer=False,
                margin={"top": "0px", "right": "0px", "bottom": "0px", "left": "0px"}
            )
            merger.append(temp_pdf)
            
        with open(output_pdf, "wb") as f:
            merger.write(f)
        
        merger.close()
        for f in temp_files:
            if os.path.exists(f):
                os.remove(f)
                
        await browser.close()

@app.route('/')
def index():
    # Load the template file
    with open('index.html', 'r', encoding='utf-8') as f:
        html_content = f.read()
    return render_template('editor.html', initial_content=html_content)

@app.route('/export', methods=['POST'])
def export_pdf():
    data = request.json
    html_content = data.get('html')
    
    if not html_content:
        return "No content provided", 400
    
    output_filename = f"presentation_{uuid.uuid4().hex[:8]}.pdf"
    output_path = os.path.join(script_dir, output_filename)
    
    # Run the async generation in a new event loop
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        loop.run_until_complete(generate_pdf_from_html(html_content, output_path))
    finally:
        loop.close()
    
    return send_file(output_path, as_attachment=True, download_name="presentation.pdf")

if __name__ == '__main__':
    print("Starting MIET-AI Impact Summit Presentation Builder...")
    app.run(debug=True, port=5000)
