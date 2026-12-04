import pytest
import app as application


@pytest.fixture
def client(tmp_path, monkeypatch):
    # Use a separate temporary database for testing
    test_db = tmp_path / "test_students.db"

    monkeypatch.setattr(
        application,
        "DATABASE",
        str(test_db)
    )

    application.init_db()

    application.app.config["TESTING"] = True

    with application.app.test_client() as client:
        yield client


def login(client, username, password):
    return client.post(
        "/api/login",
        json={
            "username": username,
            "password": password
        }
    )


# TEST 1: Successful admin login
def test_admin_login(client):
    response = login(client, "admin", "admin123")

    assert response.status_code == 200
    assert response.json["role"] == "admin"


# TEST 2: Invalid login
def test_invalid_login(client):
    response = login(client, "admin", "wrongpassword")

    assert response.status_code == 401


# TEST 3: Unauthorized users cannot access records
def test_unauthorized_access(client):
    response = client.get("/api/students")

    assert response.status_code == 401


# TEST 4: Admin can add a student
def test_admin_add_student(client):
    login(client, "admin", "admin123")

    response = client.post(
        "/api/students",
        json={
            "roll_no": "104",
            "name": "Kartik Patil",
            "course": "Computer Science",
            "email": "kartik@example.com"
        }
    )

    assert response.status_code == 201


# TEST 5: Student cannot add another student
def test_student_cannot_add_student(client):
    login(client, "student1", "student123")

    response = client.post(
        "/api/students",
        json={
            "roll_no": "105",
            "name": "New Student",
            "course": "Computer Science"
        }
    )

    assert response.status_code == 403


# TEST 6: Faculty can update marks and attendance
def test_faculty_update_academic(client):
    login(client, "faculty", "faculty123")

    response = client.put(
        "/api/students/1/academic",
        json={
            "marks": 95,
            "attendance": 98
        }
    )

    assert response.status_code == 200


# TEST 7: Marks above 100 are rejected
def test_invalid_marks(client):
    login(client, "faculty", "faculty123")

    response = client.put(
        "/api/students/1/academic",
        json={
            "marks": 150,
            "attendance": 90
        }
    )

    assert response.status_code == 400


# TEST 8: Student can view only their own record
def test_student_sees_only_own_record(client):
    login(client, "student1", "student123")

    response = client.get("/api/students")

    assert response.status_code == 200
    assert len(response.json) == 1
    assert response.json[0]["roll_no"] == "101"


# TEST 9: Admin can export student records as CSV
def test_csv_export(client):
    login(client, "admin", "admin123")

    response = client.get("/api/export")

    assert response.status_code == 200
    assert "text/csv" in response.content_type