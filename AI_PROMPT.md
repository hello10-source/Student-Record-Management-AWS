# AI Prompt Documentation

## Project Title
Student Record Management System on AWS – Case Study S2

## Original Project Prompt

Act as a cloud computing project developer and help design and implement a Student Record Management System using Python Flask and AWS-related services.

The application should support approximately 2,000 students and 50 concurrent users, with student data stored securely.

### Functional Requirements

1. Create a login system with three roles:
   - Admin
   - Faculty
   - Student

2. Admin should be able to:
   - Add student records.
   - Edit student records.
   - Delete student records.
   - Search student records.
   - View marks and attendance.

3. Faculty should be able to:
   - View student records.
   - Update marks and attendance.
   - Export student records as CSV.

4. Students should be able to:
   - View only their own academic records.
   - Access their information in read-only mode.

5. Provide a dashboard displaying:
   - Total students.
   - Average marks.
   - Average attendance.

### Cloud Architecture Requirements

Design the proposed architecture using:

- Amazon EC2 for application hosting.
- Amazon VPC for network isolation.
- IAM for access management.
- Amazon RDS for relational database management.
- Amazon S3 for backup storage.

Use Boto3, the AWS SDK for Python, to communicate with the S3-compatible service provided by Floci.

### Technical Requirements

- Backend: Python Flask.
- Frontend: HTML, CSS and JavaScript.
- Local database: SQLite for the working prototype.
- Cloud storage: Floci S3 using Boto3.
- Testing: Pytest.

### Security Requirements

- Password hashing.
- Role-based authorization.
- Students must only access their own records.
- Validate marks and attendance between 0 and 100.
- Restrict student record modifications to authorized roles.

### Backup Requirements

- Export student records into CSV format.
- Upload the CSV backup to the Floci S3 bucket.
- Verify that the uploaded object exists in the bucket.

### Testing Requirements

Create automated tests for:

- Successful login.
- Invalid login.
- Unauthorized access.
- Student creation.
- Role-based permissions.
- Academic updates.
- Invalid marks.
- Student data privacy.
- CSV export.

## Implementation Note

The current prototype implements Flask, SQLite, role-based access, student management, CSV export and Floci S3 backup.

EC2, VPC, IAM and RDS are included in the proposed AWS architecture but have not been deployed as live AWS infrastructure.