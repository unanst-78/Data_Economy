from flask import Flask, render_template, request, redirect, url_for
import os
import pandas as pd
import matplotlib.pyplot as plt
import openai  # jika pakai GPT

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'

# API Key OpenAI (jika digunakan)
openai.api_key = "your_openai_api_key"

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload():
    file = request.files['file']
    if file:
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        file.save(filepath)

        ext = file.filename.split('.')[-1]
        if ext == 'csv':
            return redirect(url_for('dashboard_csv', filename=file.filename))
        elif ext == 'txt':
            return redirect(url_for('dashboard_txt', filename=file.filename))
    return "Invalid file type"

@app.route('/dashboard/csv/<filename>')
def dashboard_csv(filename):
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    df = pd.read_csv(filepath)

    # Buat grafik
    plt.figure()
    df.plot(x='Date', y=['Inflation', 'InterestRate'])
    chart_path = os.path.join('static', 'chart.png')
    plt.savefig(chart_path)
    plt.close()

    return render_template('dashboard_csv.html', chart_path=chart_path)

@app.route('/dashboard/txt/<filename>')
def dashboard_txt(filename):
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    with open(filepath, 'r') as f:
        content = f.read()

    # Kirim ke OpenAI GPT (atau simulasi)
    prompt = f"Ringkas dan jelaskan isi laporan ini secara singkat untuk manajemen Bank Indonesia:\n\n{content}"
    try:
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}]
        )
        summary = response['choices'][0]['message']['content']
    except:
        summary = "Simulasi: Laporan menunjukkan tren positif dalam inflasi dan cadangan devisa..."

    return render_template('dashboard_txt.html', summary=summary)

if __name__ == '__main__':
    os.makedirs('uploads', exist_ok=True)
    app.run(debug=True)
 
@app.route('/dashboard')
def dashboard():
    return render_template("dashboard.html", charts={
        "Inflasi": {
            "html": "plots/inflasi.html",
            "png": "plots/inflasi.png"
        },
        "Suku Bunga": {
            "html": "plots/suku_bunga.html",
            "png": "plots/suku_bunga.png"
        },
        "Cadangan": {
            "html": "plots/cadangan.html",
            "png": "plots/cadangan.png"
        },
        "Transaksi": {
            "html": "plots/transaksi.html",
            "png": "plots/transaksi.png"
        }
    })
