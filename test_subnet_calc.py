import unittest

from subnet_calc import hosts_to_prefix, subnet_info, to_binary, vlsm


class SubnetInfoTests(unittest.TestCase):
    def test_slash_26(self):
        info = subnet_info("192.168.1.130/26")
        self.assertEqual(info["network"], "192.168.1.128")
        self.assertEqual(info["broadcast"], "192.168.1.191")
        self.assertEqual(info["first_host"], "192.168.1.129")
        self.assertEqual(info["last_host"], "192.168.1.190")
        self.assertEqual(info["usable_hosts"], 62)
        self.assertEqual(info["mask"], "255.255.255.192")
        self.assertEqual(info["wildcard"], "0.0.0.63")

    def test_separate_mask(self):
        info = subnet_info("10.0.0.5", "255.255.255.0")
        self.assertEqual(info["network"], "10.0.0.0")
        self.assertEqual(info["prefix"], 24)
        self.assertEqual(info["class"], "A")
        self.assertTrue(info["private"])

    def test_slash_30_and_31_and_32(self):
        self.assertEqual(subnet_info("10.1.1.1/30")["usable_hosts"], 2)
        self.assertEqual(subnet_info("10.1.1.0/31")["usable_hosts"], 2)
        self.assertEqual(subnet_info("10.1.1.1/32")["usable_hosts"], 1)

    def test_public_class_c(self):
        info = subnet_info("200.10.10.10/24")
        self.assertEqual(info["class"], "C")
        self.assertFalse(info["private"])

    def test_binary(self):
        self.assertEqual(to_binary("255.255.255.192"), "11111111.11111111.11111111.11000000")


class VlsmTests(unittest.TestCase):
    def test_hosts_to_prefix(self):
        self.assertEqual(hosts_to_prefix(2), 30)
        self.assertEqual(hosts_to_prefix(12), 28)
        self.assertEqual(hosts_to_prefix(30), 27)
        self.assertEqual(hosts_to_prefix(60), 26)
        self.assertEqual(hosts_to_prefix(62), 26)
        self.assertEqual(hosts_to_prefix(63), 25)

    def test_vlsm_allocation(self):
        result = vlsm("192.168.10.0/24", [12, 60, 2, 30])
        nets = [f'{i["network"]}/{i["prefix"]}' for _, i in result]
        self.assertEqual(nets, [
            "192.168.10.0/26",
            "192.168.10.64/27",
            "192.168.10.96/28",
            "192.168.10.112/30",
        ])

    def test_vlsm_too_big(self):
        with self.assertRaises(ValueError):
            vlsm("192.168.10.0/24", [200, 100])


if __name__ == "__main__":
    unittest.main()
