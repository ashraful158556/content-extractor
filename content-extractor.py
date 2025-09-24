import gradio as gr
import requests
from bs4 import BeautifulSoup

def extract_user_readable_text_between_h1_and_footer(element):
    texts = []
    extracting = False

    for child in element.descendants:
        if isinstance(child, str):
            continue

        if child.name == 'footer':
            break

        if child.name == 'h1':
            extracting = True

        if extracting:
            if child.name and child.name.startswith('h'):
                texts.append(child.get_text(strip=True))
            elif child.name == 'p':
                texts.append(child.get_text(strip=True))
            elif child.name in ['ul', 'ol']:
                for li in child.find_all('li', recursive=False):
                    texts.append(li.get_text(strip=True))
            elif child.name == 'table':
                for row in child.find_all('tr', recursive=False):
                    cells = [cell.get_text(strip=True) for cell in row.find_all(['td', 'th'], recursive=False)]
                    if cells:
                        texts.append(" | ".join(cells))
            elif 'faq' in child.get('class', []):
                question = child.find(class_='question')
                answer = child.find(class_='answer')
                if question and answer:
                    texts.append(f"Q: {question.get_text(strip=True)}")
                    texts.append(f"A: {answer.get_text(strip=True)}")
    return texts

def extract_from_url(url):
    try:
        response = requests.get(url)
        soup = BeautifulSoup(response.text, "html.parser")
        body = soup.body
        if body is None:
            return "No <body> tag found in this page."
        texts = extract_user_readable_text_between_h1_and_footer(body)
        return "\n\n".join(texts) if texts else "No content found between <h1> and <footer>."
    except Exception as e:
        return f"Error: {e}"

def extract_from_html(html):
    try:
        soup = BeautifulSoup(html, "html.parser")
        body = soup.body
        if body is None:
            return "No <body> tag found in this HTML."
        texts = extract_user_readable_text_between_h1_and_footer(body)
        return "\n\n".join(texts) if texts else "No content found between <h1> and <footer>."
    except Exception as e:
        return f"Error: {e}"

with gr.Blocks(title="User-Readable HTML Extractor") as demo:
    gr.Markdown("## 🧠 User-Readable Text Extractor (From `<h1>` to Before `<footer>`)")
    
    with gr.Tab("🔗 From URL"):
        url_input = gr.Textbox(label="Enter URL")
        url_button = gr.Button("Extract")
        url_output = gr.Textbox(label="Extracted Text", lines=20)
        url_button.click(fn=extract_from_url, inputs=url_input, outputs=url_output)

    with gr.Tab("📝 From Pasted HTML"):
        html_input = gr.Textbox(label="Paste Full HTML Here", lines=15)
        html_button = gr.Button("Extract")
        html_output = gr.Textbox(label="Extracted Text", lines=20)
        html_button.click(fn=extract_from_html, inputs=html_input, outputs=html_output)

    gr.Markdown("⬇️ You can copy the text manually or use browser's Save As to save output.")

demo.launch()
