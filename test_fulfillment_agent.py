import unittest

import fulfillment_agent


class ReservationTests(unittest.TestCase):
    def setUp(self) -> None:
        fulfillment_agent.STOCK["canvas-tote"] = 7
        fulfillment_agent.RESERVATIONS.clear()

    def test_reservation_id_prevents_a_second_stock_decrement(self) -> None:
        first = fulfillment_agent.reserve_stock("canvas-tote", 2, "call_123")
        second = fulfillment_agent.reserve_stock("canvas-tote", 2, "call_123")

        self.assertEqual(first, second)
        self.assertEqual(fulfillment_agent.STOCK["canvas-tote"], 5)


if __name__ == "__main__":
    unittest.main()
