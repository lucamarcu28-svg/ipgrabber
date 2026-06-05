from flask import Flask, request, Response, jsonify, redirect
import logging
from datetime import datetime
import re

app = Flask(__name__)

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s', handlers=[logging.StreamHandler()])

TRACKING_GIF = bytes([0x47,0x49,0x46,0x38,0x39,0x61,0x01,0x00,0x01,0x00,0x80,0x00,0x00,0xff,0xff,0xff,0x00,0x00,0x00,0x21,0xf9,0x04,0x00,0x00,0x00,0x00,0x00,0x2c,0x00,0x00,0x00,0x00,0x01,0x00,0x01,0x00,0x00,0x02,0x02,0x44,0x01,0x00,0x3b])

# Cat image from the repo (small cute cat PNG bytes - or we can serve a real one)
# For now, we return the tracking GIF as the "image"

@app.route('/')
def index():
    real_ip = request.headers.get('X-Forwarded-For', request.remote_addr)
    ua = request.headers.get('User-Agent', 'Unknown')
    print(f"[+] {datetime.now().strftime('%H:%M:%S')} | IP: {real_ip} | UA: {ua[:50]}")
    return redirect('https://www.google.com')

@app.route('/<path:filename>')
def catch_all(filename):
    # Log IP for any request
    real_ip = request.headers.get('X-Forwarded-For', request.remote_addr)
    ua = request.headers.get('User-Agent', 'Unknown')
    ref = request.headers.get('Referer', 'Direct')
    print(f"[+] {datetime.now().strftime('%H:%M:%S')} | IP: {real_ip} | File: {filename} | UA: {ua[:50]} | Ref: {ref[:50]}")
    
    # If it looks like an image, return the GIF
    if re.search(r'\.(jpg|jpeg|png|gif|ico|bmp|webp)$', filename, re.I):
        return Response(TRACKING_GIF, mimetype='image/gif')
    
    return jsonify({"ip": real_ip})

@app.route('/logs')
def view_logs():
    # Simple log viewer - shows recent captures
    return '''
    <html><body style="background:#111;color:#0f0;font-family:monospace;padding:20px">
    <h2>IP Grabber Logs</h2>
    <p>Check your Render dashboard → Logs tab for live IP captures.</p>
    <p>Send someone: <code>https://ipgrabber-y3s1.onrender.com/image.jpg</code></p>
    </body></html>
    '''

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=10000)
