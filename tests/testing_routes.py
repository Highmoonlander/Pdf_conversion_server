import requests

BASE_URL = "http://localhost:8000/convert"

def test_convert_pdf():
    with open("tests/data/docm_sample.docm", "rb") as f:
        response = requests.post(BASE_URL, files={"file": f})
    assert response.status_code == 200
    assert "job_id" in response.json()
    print("PDF Conversion Test Passed:", response.json())

test_convert_pdf()