
from flask import Flask, request, send_file
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import timedelta
import io

app = Flask(__name__)

@app.route('/generate-gantt', methods=['POST'])
def generate_gantt():
    file = request.files['file']
    df = pd.read_excel(file, engine="openpyxl")
    df = df[['Milestone', 'Start', 'Finish', 'Remark']]
    df = df.dropna(subset=['Start', 'Finish'])
    df['Start'] = pd.to_datetime(df['Start'])
    df['Finish'] = pd.to_datetime(df['Finish'])
    df = df.sort_values(by='Start')
    fig, ax = plt.subplots(figsize=(12, 8))
    for i, row in enumerate(df.itertuples()):
        duration_days = (row.Finish - row.Start).days
        ax.barh(row.Milestone, duration_days, left=row.Start, color="skyblue")
        if isinstance(row.Remark, str):
            ax.text(row.Start + timedelta(days=1), i, row.Remark[:50], va='center', fontsize=8)
    ax.xaxis_date()
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d'))
    plt.xticks(rotation=30)
    ax.set_xlabel("Date")
    ax.set_ylabel("Milestone")
    ax.set_title("Project Timeline Overview")
    plt.tight_layout()
    img_bytes = io.BytesIO()
    plt.savefig(img_bytes, format='png')
    img_bytes.seek(0)
    plt.close(fig)
    return send_file(img_bytes, mimetype='image/png', as_attachment=True, download_name='gantt_chart.png')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
