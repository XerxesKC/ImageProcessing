import io
import json
import unittest

import cv2
import numpy as np

from app import create_app


class FlaskAppTests(unittest.TestCase):
    def setUp(self):
        self.client = create_app({"TESTING": True}).test_client()

    def _png_file(self):
        image = np.full((16, 16, 3), 120, dtype=np.uint8)
        ok, buffer = cv2.imencode(".png", image)
        self.assertTrue(ok)
        return io.BytesIO(buffer.tobytes())

    def test_methods_endpoint_returns_method_metadata(self):
        response = self.client.get("/methods")
        self.assertEqual(response.status_code, 200)
        payload = response.get_json()
        self.assertIn("methods", payload)
        self.assertIn("grayscale", payload["methods"])

    def test_process_endpoint_returns_processed_data_url(self):
        response = self.client.post(
            "/process",
            data={
                "image": (self._png_file(), "sample.png"),
                "method": "grayscale",
                "params": json.dumps({}),
            },
            content_type="multipart/form-data",
        )
        self.assertEqual(response.status_code, 200)
        payload = response.get_json()
        self.assertTrue(payload["image"].startswith("data:image/png;base64,"))
        self.assertIn("description", payload)

    def test_process_endpoint_rejects_missing_image(self):
        response = self.client.post("/process", data={"method": "grayscale"})
        self.assertEqual(response.status_code, 400)
        self.assertIn("error", response.get_json())


if __name__ == "__main__":
    unittest.main()
