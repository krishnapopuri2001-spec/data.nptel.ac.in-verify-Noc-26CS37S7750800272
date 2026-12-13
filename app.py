import io
import os
import sqlite3
from flask import Flask, abort, render_template_string, request, send_file
import qrcode

app = Flask(__name__)
DB_PATH = "certificates.db"
CERT_IMAGE_URL = "https://i.ibb.co/ds6ZhqxN/nptel2.jpg"
ROLL_NO = "NPTEL26CS37S1150800272"


def init_db():
  with sqlite3.connect(DB_PATH) as conn:
    conn.execute("""
            CREATE TABLE IF NOT EXISTS certificates (
                roll_no TEXT PRIMARY KEY,
                image_url TEXT NOT NULL
            )
        """)
    conn.execute(
        """
            INSERT OR REPLACE INTO certificates VALUES (?, ?)
        """,
        (ROLL_NO, CERT_IMAGE_URL),
    )


HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Certificate Verification - {{ cert[0] }}</title>
    <style>
        body {
            background-color: #f4f6f8;
            display: flex;
            justify-content: center;
            align-items: flex-start;
            min-height: 100vh;
            margin: 0;
            padding: 16px;
            box-sizing: border-box;
        }
        .cert-preview {
            text-align: center;
            max-width: 100%;
            margin-top: 8px;
        }
        .cert-preview img {
            max-width: 100%;
            max-height: 95vh;
            height: auto;
            border-radius: 6px;
            box-shadow: 0 4px 20px rgba(0, 0, 0, 0.12);
        }
    </style>
</head>
<body>
    <div class="cert-preview">
        <img src="{{ cert[1] }}" alt="Certificate">
    </div>
</body>
</html>
"""

init_db()


@app.route("/")
def index():
  with sqlite3.connect(DB_PATH) as conn:
    cert = conn.execute(
        "SELECT roll_no, image_url FROM certificates WHERE roll_no = ?",
        (ROLL_NO,),
    ).fetchone()
  if not cert:
    return "<h3>Certificate record not found.</h3>", 404
  return render_template_string(HTML_TEMPLATE, cert=cert)


@app.route("/verify")
def verify():
  roll_no = request.args.get("q", "").strip()
  if not roll_no:
    abort(400, "Missing certificate ID")

  with sqlite3.connect(DB_PATH) as conn:
    cert = conn.execute(
        "SELECT roll_no, image_url FROM certificates WHERE roll_no = ?",
        (roll_no,),
    ).fetchone()

  if not cert:
    return "<h3>Certificate record not found.</h3>", 404

  return render_template_string(HTML_TEMPLATE, cert=cert)


@app.route("/qr/<roll_no>")
def generate_qr(roll_no):
  base_url = request.host_url.rstrip("/")
  verify_url = f"{base_url}/verify?q={roll_no}"
  img = qrcode.make(verify_url)
  buf = io.BytesIO()
  img.save(buf, format="PNG")
  buf.seek(0)
  return send_file(buf, mimetype="image/png")


if __name__ == "__main__":
  port = int(os.environ.get("PORT", 5000))
  app.run(host="0.0.0.0", port=port)
