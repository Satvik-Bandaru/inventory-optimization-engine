import unittest
from Inventory_Optimization_Engine import simulate_inventory


class TestInventoryEngine(unittest.TestCase):

    def test_normal_demand(self):
        result = simulate_inventory([10], 0, 100)

        self.assertEqual(result["Lost Sales"], 0)
        self.assertEqual(result["Ending Inventory"], 290)
        self.assertEqual(result["Fill Rate"], 100)

    def test_stockout(self):
        result = simulate_inventory([400], 0, 100)

        self.assertEqual(result["Lost Sales"], 100)
        self.assertEqual(result["Ending Inventory"], 0)
        self.assertEqual(result["Fill Rate"], 75)

    def test_supplier_lead_time(self):
        result = simulate_inventory(
            [0] * 7 + [301], 300, 100
        )

        self.assertEqual(result["Lost Sales"], 0)
        self.assertEqual(result["Ending Inventory"], 99)

    def test_no_early_delivery(self):
        result = simulate_inventory(
            [0] * 6 + [301], 300, 100
        )

        self.assertEqual(result["Lost Sales"], 1)

    def test_duplicate_orders(self):
        result = simulate_inventory(
            [0, 0, 0], 300, 100
        )

        self.assertEqual(result["Orders Placed"], 1)

    def test_cost_calculation(self):
        result = simulate_inventory(
            [100] * 30, 400, 700
        )

        expected_cost = (
            result["Holding Cost"]
            + result["Ordering Cost"]
            + result["Stockout Cost"]
        )

        self.assertAlmostEqual(
            result["Total Cost"], expected_cost
        )

    def test_zero_demand(self):
        result = simulate_inventory([0] * 30, 0, 100)

        self.assertEqual(result["Lost Sales"], 0)
        self.assertEqual(result["Fill Rate"], 100)


if __name__ == "__main__":
    unittest.main()
    