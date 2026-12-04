# Student Record Management System on AWS

## 1. Project Overview

The Student Record Management System is a web-based academic management application designed to manage student information, marks and attendance.

It provides role-based access for administrators, faculty members and students.

The project demonstrates AWS cloud architecture concepts using a local implementation with Python Flask, SQLite, Boto3 and Floci S3 emulation.

## 2. Main Features

- Admin, Faculty and Student login.
- Role-based access control.
- Add, edit and delete student records.
- Search students by roll number, name or course.
- Update student marks and attendance.
- Students can view only their own records.
- Export student records as CSV.
- Upload CSV backups to Floci S3 using Boto3.
- Dashboard displaying total students, average marks and attendance.

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web application framework |
| SQLite | Local relational database |
| HTML | Dashboard structure |
| CSS | Dashboard styling |
| JavaScript | Frontend functionality |
| Boto3 | AWS SDK for Python |
| Floci | Local AWS service emulation |
| Amazon S3 API | Cloud backup storage |
| Pytest | Automated testing |

## 4. AWS Architecture

The proposed AWS deployment architecture includes:

- Amazon EC2 – Application hosting.
- Amazon VPC – Network isolation.
- IAM – Access management.
- Amazon RDS – Managed relational database.
- Amazon S3 – Backup storage.

The current local implementation uses SQLite for student records and Floci S3 for cloud-storage emulation. EC2, VPC, IAM and RDS are represented in the proposed architecture and are not claimed as deployed AWS infrastructure.

## 5. Demo Login Credentials

| Role | Username | Password |
|---|---|---|
| Admin | admin | admin123 |
| Faculty | faculty | faculty123 |
| Student | student1 | student123 |

These are demonstration credentials only.

## 6. Installation and Execution

### Step 1: Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd Kartik_Student_Record_Management_AWS
```

### Step 2: Create a virtual environment

```bash
python -m venv venv
```

### Step 3: Activate the environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 4: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Configure environment variables

Create a `.env` file using `.env.example` as a reference.

Configure the Flask secret key and Floci S3 connection details.

### Step 6: Start Floci

Ensure Floci is running and its S3 service is available at the configured endpoint.

### Step 7: Run the application

```bash
python app.py
```

Open:

```text
http://127.0.0.1:5001
```

## 7. S3 Backup

The application uses Boto3 to upload student records in CSV format to the Floci S3 bucket.

Bucket name:

```text
kartik-student-records
```

Backup filename:

```text
student_records_backup.csv
```

The backup operation is available to Admin and Faculty users.

## 8. Testing

Automated testing is performed using Pytest.

The project includes nine automated tests covering:

1. Successful admin login.
2. Invalid login rejection.
3. Unauthorized access protection.
4. Admin student creation.
5. Student permission restrictions.
6. Faculty academic updates.
7. Invalid marks validation.
8. Student record privacy.
9. CSV export.

Run the tests:

```bash
python -m pytest -v
```

All nine automated tests passed in the local test environment.

The Floci S3 backup was also independently verified using Boto3.

## 9. Project Structure

```text
Kartik_Student_Record_Management_AWS/
│
├── app.py
├── cloud_storage.py
├── requirements.txt
├── .env.example
├── README.md
├── AI_PROMPT.md
├── architecture.svg
├── TEST_RUN_OUTPUT.txt
├── test_results.csv
│
├── templates/
│   ├── login.html
│   └── dashboard.html
│
├── static/
│   ├── style.css
│   └── app.js
│
├── tests/
│   └── test_app.py
│
└── evidence/
    └── screenshots
```

## 10. Conclusion

This project demonstrates a student record management application with authentication, role-based access, academic record management, CSV export and cloud-storage backup.

It combines Python web development with AWS-related services and automated testing to demonstrate the fundamentals of cloud-based application development.