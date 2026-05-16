import io
import unittest

import cv2
import numpy as np

from app import app


class FlaskAppTests(unittest.TestCase):
    def setUp(self):
        app.config.update(TESTING=True)
        self.client = app.test_client()

    def _png_bytes(self):
        image = np.full((24, 32, 3), 180, dtype=np.uint8)
        ok, encoded = cv2.imencode(".png", image)
        self.assertTrue(ok)
        return encoded.tobytes()

    def test_methods_endpoint_returns_categories(self):
        response = self.client.get("/api/methods")

        self.assertEqual(response.status_code, 200)
        self.assertIn("categories", response.get_json())

    def test_upload_and_process_image(self):
        upload = self.client.post(
            "/api/upload",
            data={"image": (io.BytesIO(self._png_bytes()), "sample.png")},
            content_type="multipart/form-data",
        )
        self.assertEqual(upload.status_code, 200)
        uploaded = upload.get_json()
        self.assertTrue(uploaded["success"])

        process = self.client.post(
            "/api/process",
            json={
                "filename": uploaded["filename"],
                "category": "enhancement",
                "method": "brightness",
                "params": {"beta": 20},
            },
        )

        self.assertEqual(process.status_code, 200)
        payload = process.get_json()
        self.assertTrue(payload["success"])
        self.assertIn("result_url", payload)
        self.assertIn("download_url", payload)


if __name__ == "__main__":
    unittest.main()
