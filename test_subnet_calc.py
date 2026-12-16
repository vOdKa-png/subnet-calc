import ipaddress
import random
import unittest

from subnet_calc import (QUESTION_TYPES, check_answer, hosts_to_prefix, make_question,
                         run_quiz, subnet_info, to_binary, vlsm)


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


class QuizTests(unittest.TestCase):
    def test_every_question_type_in_both_languages(self):
        rng = random.Random(1)
        for lang in ("en", "tr"):
            for kind in QUESTION_TYPES:
                q = make_question(rng, lang, kind)
                self.assertEqual(q["kind"], kind)
                self.assertTrue(q["prompt"] and q["answer"] and q["hint"])

    def test_answers_are_correct(self):
        rng = random.Random(42)
        for _ in range(300):
            q = make_question(rng)
            if q["kind"] in ("network", "broadcast", "first_host", "last_host"):
                ip, prefix = q["prompt"].split(" of ")[1].rstrip("?").split("/")
                self.assertEqual(q["answer"], subnet_info(f"{ip}/{prefix}")[q["kind"]])
            elif q["kind"] == "prefix":
                mask = q["prompt"].split("mask ")[1].rstrip("?")
                self.assertEqual(int(q["answer"]),
                                 ipaddress.IPv4Network(f"0.0.0.0/{mask}").prefixlen)

    def test_generated_ips_are_private(self):
        rng = random.Random(7)
        for _ in range(200):
            q = make_question(rng, kind="network")
            ip = q["prompt"].split(" of ")[1].split("/")[0]
            self.assertTrue(ipaddress.IPv4Address(ip).is_private)

    def test_check_answer(self):
        q = {"answer": "24"}
        self.assertTrue(check_answer(q, "/24"))
        self.assertTrue(check_answer(q, " 24 "))
        self.assertFalse(check_answer(q, "25"))

    def test_run_quiz_scores_and_quits(self):
        # Answer everything correctly by peeking at the same seeded questions
        rng = random.Random(5)
        answers = iter([make_question(rng)["answer"] for _ in range(3)])
        lines = []
        score = run_quiz(3, seed=5, ask=lambda _: next(answers), out=lines.append)
        self.assertEqual(score, 3)
        self.assertIn("Score: 3/3", lines)
        # one wrong answer, then 'q' stops the quiz early
        replies = iter(["wrong", "q"])
        score = run_quiz(5, lang="tr", seed=5, ask=lambda _: next(replies), out=lines.append)
        self.assertEqual(score, 0)
        self.assertIn("Puan: 0/1", lines)


if __name__ == "__main__":
    unittest.main()
