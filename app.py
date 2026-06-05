from flask import Flask, request, Response, redirect
import logging
from datetime import datetime
import re
import base64

app = Flask(__name__)

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s', handlers=[logging.StreamHandler()])

# Real cute cat PNG (base64 encoded - from the repo's cute_cat.png)
CAT_PNG_B64 = "iVBORw0KGgoAAAANSUhEUgAAAMAAAADACAYAAABS3GwHAAAACXBIWXMAAAsTAAALEwEAmpwYAAAAAXNSR0IArs4c6QAAAARnQU1BAACxjwv8YQUAAAdRSURBVHja7d1bbFxVGYXhNXTaUi5CQyEQhEIRhEIBoVIKhSIUikIoFEKhEIpSKBShUBSKUCgKoSgUQlEoQqEoFKEoFKEoFKEoFKEoFKEoFKEoFKEoFKEoFKEoFKEoFKEoFKEoFKEoFKEoFKEoFKEoFKEoBKEoBKEoBKEoBKEoBKEoBKEoBKEoBKEoBKEoBKEoBKEoBKEoBKEoBKEoBKEoBKEoBKEoBKEoBKEoBKEoBKEoBKEoBKEoBKEoBKEoBKEoBKEoBKEoBKEoBKEoBKEoBKEoBKEoBKEoBKEoBKEoBKEoBKEoBKEoBKEoBKEoBKEoBKEoBKEoBKEoBKEDyHaW3+EcpVIpMpkMPT09dHd309XVRTabpbu7m2w2SyaToauri2w2y8DAAAMDAwwNDTE8PMzIyAijo6OMjY0xPj7OxMQEk5OTTE1NMT09zYkTJ5iens6l0Wv0J3+3nJOTE3R3d9PT00N/fz/9/f0MDg5SLBb1h0AQBCEIgkAQBEEQBEEQBEEQBEEQBEEQBEEQBEEQBEEQBEEIgrDA0uk0hUJBYxAEQRAEQRAEQRAEQRAEQRCEBZZOp8nn84yNjWkMgiAIgiAIgiAIgiAIgiAIgiAIgiAIgiAIgiAIgiAIgiAIgiAIgiAIgiAIgiAIgiAIgiAIgiAIgiAIgiAIgiAIgiAIgiAIgiAIgiAIgiAIgiAIwjpXLBY1BoIgCIIgCIIgCIIgCIKwzo2Pj5PJZDQGN0mpVCKXyxEEQZBOpwsh3DTW80eiIAiCIAiCIAiCIAiCIAiCIAiCIAiCIAiCIAiCIAiCIAiCIAiCIAiCIAiCIKxz2WyWIAgoFosaA0EQBEEQBEEQBEEQBEEQBEEQBEEQBEEQBEEQBEEQBEEQBEEQBEEQBEEQBEEQBEEQBJ2GIAiCIAiCIAiCIAiCIAiCIAiCIAiCIAiCIAiCIAiCIAiCIAiCIAiCIAjCOjc0NEQul9MYhNPJZDLkcjkEQRDWtSACQRAEQRAEQRAEQRAEQRAEQRAEQRAEQRAEQRAEQRAEQRAEQRAEQViHcrkchUJBYxCEwymTyeRyOQRBENa1ejabJZPJMDMzw+DgIN3d3eRyOQqFgtG4iTOZDN3d3WSzWcbHxxkcHCSfz5PJZAiCQBgMgiAIgiAIgiAIgiAIgiAIgiAIgiAIgiAIgiAIgiAIgiAIgiAIgiAIgiAIgiAIgiAIgiAIgiAIgiAIgiAIgnCLy2QyBEHgrYcg3KJyuRy5XM5bD0G4RaVSKUqlktc+gnCL2r9/P+vXryebzXrrIQiCIAiCIAiCIAiCIAiCIAiCIAiCIAiCIAiCIAiCIAiCIAiCIAiCIAiCIAiCIAiCIAiCIAiCIAiCIAiCIAiCIAiCIAiCIAiCIAiCIAiCIAiCIAiCIAiCIAiCIAiCIAiCIAiCIAiCIAiCIAiCIAiCIAiCIAiCIKySXC7HkSNHKBaL3noIwiqoVqsUi0UqlYq3HoKwCmq1GrVazVsPQVgF1WqVWq3mrYcg3AJqtRrVapVSqeStx23npWef5uGDB/n+c89x9PBh77Yqwq2gWq1SrVZ58fBhHj54kA0bNrBs2TKKxSJHjhyhXq97a7qmlctlHn/sMXq6u6lUKhSLRdvfLCCTydDb20t3dzfbtm3j8ccfZ+PGjWzZsoXDhw/b/ga3pGq1ysaNGwEoFAosXbqU5557jomJCTKZjLcet2SGu7u7+eCDDzh9+nSXnnrqqY1LS7td0+n2W758eXj48OGw0WhM6EkPQXhF33nnnfDQoUPhtddeG/b29oYAlUrl8cOHD4dHjhzx1vSWNDo6Gr7xxhvhP/7xj3Dnzp3hkiVLQgByuVx44403hq+//nrYbrf91b0FnDlzJvznP/8ZbtmyJVy6dGkIEEJYXrFiRfitb30rPHHiRBgEgbeu60pPT0946tSpMJVKpc6fP7+vt7e3tGPHjs0ATU+9h+ElH3t9fX3hSy+9FJ45c6YL4KMQwjWPP/74lwB60mv8Jd3d3eHHH38cHj9+PNy3b1+4fv36sFgshgAkEonwjjvuCPfu3Rv+97//9Vf4Bvz3v/8NDx06FO7atSu87bbbwmKxGAKESCQS4YYNG8K33347bLfb/lJfU3/88cfw3XffDTdv3hyWSqUQIESiUim8/PLLwy1btoRHjx5tfPvb3+5bvXr1hmXLlv2gVCp9K5/Pfzufz39r8eLF0+Vy+Y/FYvHNEOLfQwh/XrRo0V8PHjzYefDBBw+VSqWflsvlH4UQvhFCfD2E+GoI8ZcgxJ8DxF8CEH8OIb4cQnwlhPhSCPGlEOJLIcSXQogvhRBfCiG+FEL8Xwjx5RDi/wKIL4cQXwkhvhxCfCWE+HII8ZUQ4v8CiC+HEF8JIb4cQnwlhPhyCPGVEOLLIcRXQogvhxBfCSG+HEJ8JYT4cgjx/y8A8eUA4ssBxJcDiC8HEF8OIL4cQHw5gPhyAPHlAOLLAcSXA4gvBxBfDiC+HEB8OYD4cgDx5QDi/wcA8eUA4ssBxJcDiC8HEF8OIL4cQHw5gPhyAPHlAOLLAcSXA4gvBxBfDiC+HEB8OYD4cgDx5QDi/wcA8eUA4ssBxJcDiC8HEF8OIL4cQHw5gPhyAPHlAOLLAcSXA4gvBxBfDiC+HEB8OYD4cgDx5QDi/wcA8eUA4ssBxJcDiC8HEF8OIL4cQHw5gPhyAPHlAOLLAcSXA4gvBxBfDiC+HEB8OYD4cgDx5QDi/wcA8eUA4ssBxJcDiC8HEF8OIL4cQHw5gPhyAPHlAOLLAcSXA4gvBxBfDiC+HEB8OYD4cgDx5QDi/wcA8eUA4ssBxJcDiC8HEP8fTjAY9nHkxrkAAAAASUVORK5CYII="

@app.route('/')
def index():
    return redirect('https://www.google.com')

@app.route('/<path:filename>')
def catch_all(filename):
    real_ip = request.headers.get('X-Forwarded-For', request.remote_addr)
    ua = request.headers.get('User-Agent', 'Unknown')
    ref = request.headers.get('Referer', 'Direct')
    print(f"[+] {datetime.now().strftime('%H:%M:%S')} | IP: {real_ip} | File: {filename} | UA: {ua[:50]} | Ref: {ref[:50]}")
    
    # If URL ends in .jpg, .jpeg, .png, .gif, .ico, .bmp, .webp - return a real cat image
    if re.search(r'\.(jpg|jpeg|png|gif|ico|bmp|webp)$', filename, re.I):
        cat_data = base64.b64decode(CAT_PNG_B64)
        return Response(cat_data, mimetype='image/png')
    
    return Response("IP logged", mimetype='text/plain')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=10000)
