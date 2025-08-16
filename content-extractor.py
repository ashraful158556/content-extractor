import requests
from bs4 import BeautifulSoup
import tkinter as tk
from tkinter import scrolledtext, filedialog, messagebox

def extract_user_readable_text(element):
    texts = []

    for child in element.children:
        if child.name:
            # Skip footer entirely
            if child.name == 'footer':
                continue

            # Headings
            if child.name.startswith('h'):
                texts.append(child.text.strip())
            # Paragraphs
            elif child.name == 'p':
                texts.append(child.text.strip())
            # Lists
            elif child.name in ['ul', 'ol']:
                for li in child.find_all('li'):
                    texts.append(li.text.strip())
            # Tables
            elif child.name == 'table':
                for row in child.find_all('tr'):
                    cells = [cell.text.strip() for cell in row.find_all(['td','th'])]
                    texts.append(" | ".join(cells))
            # FAQs (example: div class="faq")
            elif 'faq' in child.get('class', []):
                question = child.find(class_='question')
                answer = child.find(class_='answer')
                if question and answer:
                    texts.append(f"Q: {question.text.strip()}")
                    texts.append(f"A: {answer.text.strip()}")
            else:
                # Recursively check nested elements
                texts.extend(extract_user_readable_text(child))
    return texts

def extract_from_url():
    url = url_entry.get().strip()
    if not url:
        messagebox.showerror("Error", "Please enter a URL")
        return
    try:
        response = requests.get(url)
        soup = BeautifulSoup(response.text, "html.parser")
        body = soup.body
        if body is None:
            output_text.delete(1.0, tk.END)
            output_text.insert(tk.END, "No body tag found in this page.")
            return
        texts = extract_user_readable_text(body)
        output_text.delete(1.0, tk.END)
        output_text.insert(tk.END, "\n\n".join(texts))
    except Exception as e:
        messagebox.showerror("Error", f"Failed to extract content:\n{e}")

def extract_from_html():
    html_content = html_text.get(1.0, tk.END).strip()
    if not html_content:
        messagebox.showerror("Error", "Please paste HTML content in the text box below")
        return
    try:
        soup = BeautifulSoup(html_content, "html.parser")
        body = soup.body
        if body is None:
            output_text.delete(1.0, tk.END)
            output_text.insert(tk.END, "No body tag found in this HTML.")
            return
        texts = extract_user_readable_text(body)
        output_text.delete(1.0, tk.END)
        output_text.insert(tk.END, "\n\n".join(texts))
    except Exception as e:
        messagebox.showerror("Error", f"Failed to extract content:\n{e}")

def save_to_txt():
    content = output_text.get(1.0, tk.END).strip()
    if not content:
        messagebox.showwarning("Warning", "No content to save")
        return
    file_path = filedialog.asksaveasfilename(defaultextension=".txt",
                                             filetypes=[("Text Files","*.txt")])
    if file_path:
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)
        messagebox.showinfo("Saved", f"Content saved to {file_path}")

# --- GUI ---
root = tk.Tk()
root.title("User-Readable Text Extractor (Body Tag, Footer Excluded)")

# URL input
tk.Label(root, text="Enter URL:").pack(padx=5, pady=2)
url_entry = tk.Entry(root, width=80)
url_entry.pack(padx=5, pady=2)
tk.Button(root, text="Extract from URL", command=extract_from_url).pack(padx=5, pady=2)

# OR separator
tk.Label(root, text="--- OR paste HTML/Page source below ---").pack(padx=5, pady=5)

# HTML paste box
html_text = scrolledtext.ScrolledText(root, width=100, height=15)
html_text.pack(padx=5, pady=5)
tk.Button(root, text="Extract from Pasted HTML", command=extract_from_html).pack(padx=5, pady=2)

# Output box
tk.Label(root, text="Extracted User-Readable Text:").pack(padx=5, pady=5)
output_text = scrolledtext.ScrolledText(root, width=100, height=20)
output_text.pack(padx=5, pady=5)

# Save button
tk.Button(root, text="Save as .txt", command=save_to_txt).pack(padx=5, pady=5)

root.mainloop()
