import os
import boto3
from dotenv import load_dotenv

load_dotenv()


def get_s3_client():

    endpoint = os.getenv(
        "AWS_ENDPOINT_URL",
        "http://localhost:4566"
    )

    access_key = os.getenv(
        "AWS_ACCESS_KEY_ID",
        "test"
    )

    secret_key = os.getenv(
        "AWS_SECRET_ACCESS_KEY",
        "test"
    )

    region = os.getenv(
        "AWS_DEFAULT_REGION",
        "ap-south-1"
    )

    return boto3.client(
        "s3",
        endpoint_url=endpoint,
        aws_access_key_id=access_key,
        aws_secret_access_key=secret_key,
        region_name=region
    )


def upload_backup(file_content):

    if not isinstance(file_content, (bytes, bytearray)):
        raise ValueError("CSV content must be bytes.")

    bucket_name = os.getenv(
        "S3_BUCKET",
        "kartik-student-records"
    )

    if not bucket_name:
        raise ValueError("S3 bucket name is missing.")

    s3 = get_s3_client()

    # Verify that the bucket exists
    s3.head_bucket(Bucket=bucket_name)

    # Upload CSV file
    s3.put_object(
        Bucket=bucket_name,
        Key="student_records_backup.csv",
        Body=file_content,
        ContentType="text/csv"
    )

    return (
        "Student records backup uploaded "
        "to Floci S3 successfully!"
    )