import unittest
import server


class T(unittest.TestCase):
    def test_onsite(self):
        result = server.order_details({"mode":"onsite","cutlery":2,"items":[{"id":-1}]})
        self.assertEqual(result["items"], [])
        self.assertIn("в закладі", server.order_message(result))
        self.assertNotIn("Передзвоніть",server.order_message(result))

    def test_callback(self):
        result = server.order_details({"mode":"callback","cutlery":3,"items":[{"id":-1,"qty":50}]})
        self.assertEqual(result["items"], [])
        self.assertIn("Передзвоніть",server.order_message(result))
        self.assertEqual(result["cutlery"],3)

    def test_reject(self):
        for bad in ({"mode":"x"},{"cutlery":-1},{"items":[{"id":-1,"qty":2}]}):
            with self.assertRaises(ValueError):
                server.order_details(bad)

    def test_clean(self):
        self.assertEqual(server.clean("  hi\n ", 10), "hi")

    def test_date_past(self):
        self.assertFalse(server.date_ok("2000-01-01", "10:00"))

    def test_rate_limit(self):
        for _ in range(server.RATE_LIMIT):
            self.assertFalse(server.rate_limited("1.1.1.1"))
        self.assertTrue(server.rate_limited("1.1.1.1"))


if __name__ == "__main__":
    unittest.main()
