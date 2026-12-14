# Cloud Network Experiment Dashboard

This project is a simple cloud-based dashboard for storing and analyzing network experiment results. I developed it as part of my Introduction to Cloud Computing course project to get hands-on experience with AWS services and cloud application deployment.

The application runs on an Amazon EC2 instance and uses Amazon S3 to store experiment data. Users can upload network experiment CSV files through the dashboard and view a summary of the uploaded results.

## Features

- Upload network experiment CSV files
- Store experiment files in Amazon S3
- View uploaded experiment data
- Generate a simple summary of experiment results
- Run the web application from an Amazon EC2 instance

## Technologies Used

- Amazon EC2
- Amazon S3
- Python
- Flask
- Boto3
- Pandas
- HTML/CSS

## How It Works

The Flask application runs on an EC2 instance and provides a web interface for uploading experiment files. When a CSV file is uploaded, the application stores it in an S3 bucket. The dashboard can then retrieve the file and display information about the experiment results.

This project demonstrates how a web application running on EC2 can interact with other AWS cloud services such as S3 using the AWS SDK for Python (Boto3).

## Running the Application

Install the required Python packages:

pip install -r requirements.txt

Then run:

python app.py

The application runs on port 5000.

## Author

Samreen Begum
