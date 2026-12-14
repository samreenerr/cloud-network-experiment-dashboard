from flask import Flask, request, redirect, url_for, render_template_string
import boto3
import pandas as pd
from io import BytesIO
from werkzeug.utils import secure_filename

app = Flask(__name__)

BUCKET = "samreen-network-dashboard-2026"
REGION = "us-east-2"

s3 = boto3.client("s3", region_name=REGION)

HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Network Experiment Dashboard</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            max-width: 1100px;
            margin: 40px auto;
            padding: 0 20px;
            background: linear-gradient(135deg, #eef4ff, #f8fafc);
            color: #1f2937;
        }

        h1 {
            color: #14213d;
            border-left: 6px solid #2563eb;
            padding-left: 14px;
            margin-bottom: 8px;
        }

        h2 {
            color: #1e3a5f;
        }

        .card {
            background: white;
            padding: 24px;
            margin-bottom: 22px;
            border-radius: 12px;
            border: 1px solid #e2e8f0;
            box-shadow: 0 4px 12px rgba(0,0,0,.08);
        }

        table {
            border-collapse: collapse;
            width: 100%;
        }

        th, td {
            padding: 12px;
            border-bottom: 1px solid #e5e7eb;
            text-align: left;
        }

        th {
            background: #eaf1fb;
            color: #1e3a5f;
        }

        tr:hover {
            background: #f8fafc;
        }

        button {
            background: #2563eb;
            color: white;
            border: none;
            padding: 10px 18px;
            border-radius: 6px;
            cursor: pointer;
            font-weight: bold;
        }

        button:hover {
            background: #1d4ed8;
        }

        input[type="file"] {
            padding: 8px;
            margin-right: 12px;
        }

        a {
            color: #2563eb;
            text-decoration: none;
            font-weight: 600;
        }

        a:hover {
            text-decoration: underline;
        }

        .metric {
            display: inline-block;
            margin: 10px 24px 10px 0;
            padding: 12px 16px;
            background: #f1f5f9;
            border-radius: 8px;
        }

        .metric strong {
            display: block;
            font-size: 22px;
            color: #1e3a5f;
        }

        .message {
            color: #15803d;
            font-weight: bold;
        }
    </style>
</head>

<body>

<h1>Cloud-Based Network Experiment Dashboard</h1>
<p>Upload, store, and review networking experiment CSV files using Amazon EC2 and Amazon S3.</p>

<div class="card">
    <h2>Upload Experiment CSV</h2>

    {% if message %}
        <p class="message">{{ message }}</p>
    {% endif %}

    <form method="POST" action="/upload" enctype="multipart/form-data">
        <input type="file" name="file" accept=".csv" required>
        <button type="submit">Upload to S3</button>
    </form>
</div>

<div class="card">
    <h2>Uploaded Experiments</h2>

    {% if files %}
    <table>
        <tr>
            <th>File</th>
            <th>Size</th>
            <th>Last Modified</th>
            <th>Action</th>
        </tr>

        {% for f in files %}
        <tr>
            <td>{{ f.Key }}</td>
            <td>{{ "%.1f"|format(f.Size / 1024) }} KB</td>
            <td>{{ f.LastModified }}</td>
            <td>
                <a href="/summary/{{ f.Key }}">View Summary</a>
            </td>
        </tr>
        {% endfor %}
    </table>
    {% else %}
        <p>No experiment files uploaded yet.</p>
    {% endif %}
</div>

{% if summary %}
<div class="card">
    <h2>Experiment Summary: {{ summary.filename }}</h2>

    <div class="metric">
        Rows
        <strong>{{ summary.rows }}</strong>
    </div>

    <div class="metric">
        Columns
        <strong>{{ summary.columns }}</strong>
    </div>

    {% for name, value in summary.numeric_means.items() %}
    <div class="metric">
        Avg. {{ name }}
        <strong>{{ value }}</strong>
    </div>
    {% endfor %}

    <h3>Columns</h3>
    <p>{{ summary.column_names|join(", ") }}</p>
</div>
{% endif %}

</body>
</html>
"""


def list_files():
    response = s3.list_objects_v2(Bucket=BUCKET)

    files = []
    for obj in response.get("Contents", []):
        files.append({
            "Key": obj["Key"],
            "Size": obj["Size"],
            "LastModified": obj["LastModified"].strftime("%Y-%m-%d %H:%M")
        })

    return files


@app.route("/")
def home():
    return render_template_string(
        HTML,
        files=list_files(),
        summary=None,
        message=request.args.get("message")
    )


@app.route("/upload", methods=["POST"])
def upload():
    file = request.files.get("file")

    if not file or file.filename == "":
        return redirect(url_for("home", message="Please select a CSV file."))

    filename = secure_filename(file.filename)

    if not filename.lower().endswith(".csv"):
        return redirect(url_for("home", message="Only CSV files are supported."))

    s3.upload_fileobj(
        file,
        BUCKET,
        filename,
        ExtraArgs={"ContentType": "text/csv"}
    )

    return redirect(
        url_for("home", message=f"{filename} uploaded successfully to Amazon S3.")
    )


@app.route("/summary/<path:filename>")
def summary(filename):

    response = s3.get_object(
        Bucket=BUCKET,
        Key=filename
    )

    data = response["Body"].read()

    df = pd.read_csv(BytesIO(data))

    means = {}

    for column in df.select_dtypes(include="number").columns:
        value = df[column].mean()
        means[column] = round(float(value), 3)

    result = {
        "filename": filename,
        "rows": len(df),
        "columns": len(df.columns),
        "column_names": list(df.columns),
        "numeric_means": means
    }

    return render_template_string(
        HTML,
        files=list_files(),
        summary=result,
        message=None
    )


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )
