"""Local gear transitions preserve Spark's gear and the owner's GPU reservation."""

import unittest

from r49_w import RESERVATION, check_gear


class WorkstationControlTests(unittest.TestCase):
    def setUp(self):
        self.control = dict(workstation=1, spark=2, ownerReserved=True, reservationPin=RESERVATION)

    def test_cpu_is_eligible_in_either_gear(self):
        for gear in (1, 2):
            check_gear(dict(self.control, workstation=gear), RESERVATION)

    def test_rejects_invalid_gears_and_changed_reservations(self):
        for change in (
            dict(workstation=True),
            dict(workstation=0),
            dict(workstation=3),
            dict(spark=1),
            dict(spark=2.0),
            dict(ownerReserved=False),
            dict(reservationPin="changed"),
        ):
            with self.subTest(change=change), self.assertRaises(ValueError):
                check_gear(dict(self.control, **change), RESERVATION)
        with self.assertRaises(ValueError):
            check_gear(self.control, "changed")
