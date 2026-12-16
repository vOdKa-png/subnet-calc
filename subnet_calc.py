#!/usr/bin/env python3
"""
subnet-calc - a small IPv4 subnet calculator for CCNA practice.

Usage:
    python subnet_calc.py 192.168.1.130/26
    python subnet_calc.py 10.0.0.5 255.255.255.0
    python subnet_calc.py --vlsm 192.168.10.0/24 60 30 12 2   (VLSM)
    python subnet_calc.py --quiz 10                           (practice quiz)
    python subnet_calc.py --quiz 10 --lang tr                 (Turkish quiz)
"""

import argparse
import ipaddress
import math
import random
import sys


def to_binary(addr):
    """Return an IPv4 address as dotted binary, e.g. 11000000.10101000.00000001.00000000"""
    return ".".join(f"{int(octet):08b}" for octet in str(addr).split("."))


def ip_class(addr):
    """Classful address class (historical, but still asked in CCNA)."""
    first = int(str(addr).split(".")[0])
    if first < 128:
        return "A"
    if first < 192:
        return "B"
    if first < 224:
        return "C"
    if first < 240:
        return "D (multicast)"
    return "E (reserved)"


def subnet_info(address, mask=None):
    """Return a dict describing the subnet that contains `address`.

    `address` can be '192.168.1.10/24' or '192.168.1.10' with a separate
    mask given as '255.255.255.0' or '24'.
    """
    if mask is not None:
        address = f"{address}/{mask}"
    iface = ipaddress.IPv4Interface(address)
    net = iface.network
    prefix = net.prefixlen

    if prefix == 32:
        first_host = last_host = net.network_address
        usable = 1
    elif prefix == 31:
        # RFC 3021 point-to-point links: both addresses are usable
        first_host, last_host = net.network_address, net.broadcast_address
        usable = 2
    else:
        first_host = net.network_address + 1
        last_host = net.broadcast_address - 1
        usable = net.num_addresses - 2

    return {
        "address": str(iface.ip),
        "network": str(net.network_address),
        "broadcast": str(net.broadcast_address),
        "prefix": prefix,
        "mask": str(net.netmask),
        "wildcard": str(net.hostmask),
        "first_host": str(first_host),
        "last_host": str(last_host),
        "total_addresses": net.num_addresses,
        "usable_hosts": usable,
        "class": ip_class(iface.ip),
        "private": iface.ip.is_private,
        "binary_address": to_binary(iface.ip),
        "binary_mask": to_binary(net.netmask),
    }


def hosts_to_prefix(hosts):
    """Smallest prefix length that fits `hosts` usable hosts."""
    if hosts < 1:
        raise ValueError("host count must be at least 1")
    if hosts == 1:
        return 32
    # +2 for the network and broadcast addresses (2 hosts -> /30, CCNA convention)
    bits = math.ceil(math.log2(hosts + 2))
    return 32 - bits


def vlsm(network, host_counts):
    """Allocate subnets from `network` for each host count, largest first.

    Returns a list of (requested_hosts, subnet_info_dict) in allocation order.
    Raises ValueError if the requests do not fit.
    """
    base = ipaddress.IPv4Network(network, strict=False)
    requests = sorted(host_counts, reverse=True)
    results = []
    cursor = int(base.network_address)
    end = int(base.broadcast_address)

    for hosts in requests:
        prefix = hosts_to_prefix(hosts)
        if prefix < base.prefixlen:
            raise ValueError(f"{hosts} hosts do not fit in {base}")
        size = 2 ** (32 - prefix)
        # align the cursor to the subnet size
        if cursor % size:
            cursor += size - (cursor % size)
        if cursor + size - 1 > end:
            raise ValueError(f"not enough space in {base} for {hosts} hosts")
        subnet = ipaddress.IPv4Network((cursor, prefix))
        results.append((hosts, subnet_info(str(subnet))))
        cursor += size

    return results


# ---------------------------------------------------------------------------
# Quiz mode
# ---------------------------------------------------------------------------

TEXT = {
    "en": {
        "network": "What is the network address of {ip}/{prefix}?",
        "broadcast": "What is the broadcast address of {ip}/{prefix}?",
        "first_host": "What is the first usable host of {ip}/{prefix}?",
        "last_host": "What is the last usable host of {ip}/{prefix}?",
        "usable_hosts": "How many usable hosts are in a /{prefix} network?",
        "mask": "What is the subnet mask for /{prefix}?",
        "prefix": "What is the prefix length (CIDR) of mask {mask}?",
        "wildcard": "What is the wildcard mask for /{prefix}?",
        "hint_block": "Hint: the block size in the interesting octet is 256 - {octet} = {block}.",
        "hint_octet": "Hint: /{prefix} ends exactly on an octet boundary, so the host part is whole octets.",
        "hint_hosts": "Hint: 2^(32 - {prefix}) - 2 = {hosts}.",
        "hint_mask": "Hint: {prefix} ones followed by {zeros} zeros.",
        "hint_wildcard": "Hint: wildcard = 255.255.255.255 - mask.",
        "correct": "Correct!",
        "wrong": "Wrong. The answer is {answer}.",
        "score": "Score: {score}/{total}",
        "header": "Subnetting quiz - {total} questions. Type 'q' to quit.",
    },
    "tr": {
        "network": "{ip}/{prefix} adresinin ağ (network) adresi nedir?",
        "broadcast": "{ip}/{prefix} adresinin yayın (broadcast) adresi nedir?",
        "first_host": "{ip}/{prefix} ağındaki ilk kullanılabilir host nedir?",
        "last_host": "{ip}/{prefix} ağındaki son kullanılabilir host nedir?",
        "usable_hosts": "/{prefix} bir ağda kaç kullanılabilir host vardır?",
        "mask": "/{prefix} için alt ağ maskesi (subnet mask) nedir?",
        "prefix": "{mask} maskesinin prefix uzunluğu (CIDR) kaçtır?",
        "wildcard": "/{prefix} için wildcard maskesi nedir?",
        "hint_block": "İpucu: ilgili oktette blok boyutu 256 - {octet} = {block}.",
        "hint_octet": "İpucu: /{prefix} tam oktet sınırında biter, yani host kısmı tam oktetlerden oluşur.",
        "hint_hosts": "İpucu: 2^(32 - {prefix}) - 2 = {hosts}.",
        "hint_mask": "İpucu: {prefix} tane 1, ardından {zeros} tane 0.",
        "hint_wildcard": "İpucu: wildcard = 255.255.255.255 - maske.",
        "correct": "Doğru!",
        "wrong": "Yanlış. Doğru cevap: {answer}.",
        "score": "Puan: {score}/{total}",
        "header": "Subnetting quiz'i - {total} soru. Çıkmak için 'q' yaz.",
    },
}

QUESTION_TYPES = ["network", "broadcast", "first_host", "last_host",
                  "usable_hosts", "mask", "prefix", "wildcard"]


def random_private_ip(rng):
    """A random address from one of the RFC 1918 private ranges."""
    choice = rng.randrange(3)
    if choice == 0:
        return f"10.{rng.randrange(256)}.{rng.randrange(256)}.{rng.randrange(256)}"
    if choice == 1:
        return f"172.{rng.randrange(16, 32)}.{rng.randrange(256)}.{rng.randrange(256)}"
    return f"192.168.{rng.randrange(256)}.{rng.randrange(256)}"


def _block_hint(prefix, lang):
    """Explain the 'magic number' (block size) for the interesting octet."""
    if prefix % 8 == 0:
        return TEXT[lang]["hint_octet"].format(prefix=prefix)
    mask = str(ipaddress.IPv4Network(f"0.0.0.0/{prefix}").netmask).split(".")
    octet = next(int(o) for o in mask if o != "255")
    return TEXT[lang]["hint_block"].format(octet=octet, block=256 - octet)


def make_question(rng, lang="en", kind=None):
    """Build one quiz question as a dict with prompt, answer and hint."""
    t = TEXT[lang]
    kind = kind or rng.choice(QUESTION_TYPES)
    prefix = rng.randint(16, 30)
    ip = random_private_ip(rng)
    info = subnet_info(f"{ip}/{prefix}")

    if kind in ("network", "broadcast", "first_host", "last_host"):
        prompt = t[kind].format(ip=ip, prefix=prefix)
        answer = info[kind]
        hint = _block_hint(prefix, lang)
    elif kind == "usable_hosts":
        prompt = t[kind].format(prefix=prefix)
        answer = str(info["usable_hosts"])
        hint = t["hint_hosts"].format(prefix=prefix, hosts=answer)
    elif kind == "mask":
        prompt = t[kind].format(prefix=prefix)
        answer = info["mask"]
        hint = t["hint_mask"].format(prefix=prefix, zeros=32 - prefix)
    elif kind == "prefix":
        prompt = t[kind].format(mask=info["mask"])
        answer = str(prefix)
        hint = t["hint_mask"].format(prefix=prefix, zeros=32 - prefix)
    elif kind == "wildcard":
        prompt = t[kind].format(prefix=prefix)
        answer = info["wildcard"]
        hint = t["hint_wildcard"]
    else:
        raise ValueError(f"unknown question type: {kind}")

    return {"kind": kind, "prompt": prompt, "answer": answer, "hint": hint}


def check_answer(question, given):
    """True if `given` matches the answer (ignores spaces and a leading '/')."""
    given = given.strip().lstrip("/")
    return given == question["answer"]


def run_quiz(total=10, lang="en", seed=None, ask=input, out=print):
    """Ask `total` questions and return the score."""
    t = TEXT[lang]
    rng = random.Random(seed)
    out(t["header"].format(total=total))
    score = 0
    answered = 0
    for number in range(1, total + 1):
        question = make_question(rng, lang)
        out("")
        try:
            given = ask(f"[{number}/{total}] {question['prompt']} ")
        except EOFError:
            break
        if given.strip().lower() == "q":
            break
        answered += 1
        if check_answer(question, given):
            score += 1
            out(t["correct"])
        else:
            out(t["wrong"].format(answer=question["answer"]))
            out(question["hint"])
    out("")
    out(t["score"].format(score=score, total=answered))
    return score


def print_info(info):
    rows = [
        ("Address", info["address"]),
        ("Network", f'{info["network"]}/{info["prefix"]}'),
        ("Subnet mask", info["mask"]),
        ("Wildcard mask", info["wildcard"]),
        ("Broadcast", info["broadcast"]),
        ("First host", info["first_host"]),
        ("Last host", info["last_host"]),
        ("Usable hosts", info["usable_hosts"]),
        ("Total addresses", info["total_addresses"]),
        ("Class", info["class"]),
        ("Private", "yes" if info["private"] else "no"),
        ("Binary address", info["binary_address"]),
        ("Binary mask", info["binary_mask"]),
    ]
    width = max(len(name) for name, _ in rows)
    for name, value in rows:
        print(f"{name:<{width}} : {value}")


def print_vlsm(results):
    header = f'{"Need":>5}  {"Subnet":<18} {"Mask":<16} {"Range":<33} {"Broadcast":<15}'
    print(header)
    print("-" * len(header))
    for hosts, info in results:
        rng = f'{info["first_host"]} - {info["last_host"]}'
        net = f'{info["network"]}/{info["prefix"]}'
        print(f'{hosts:>5}  {net:<18} {info["mask"]:<16} {rng:<33} {info["broadcast"]:<15}')


def main(argv=None):
    parser = argparse.ArgumentParser(description="IPv4 subnet calculator for CCNA practice")
    parser.add_argument("address", nargs="?", help="IP address, e.g. 192.168.1.10/24 or 192.168.1.10")
    parser.add_argument("extra", nargs="*", metavar="MASK|HOSTS",
                        help="mask if not given with / (e.g. 255.255.255.0), "
                             "or host counts when --vlsm is used")
    parser.add_argument("--vlsm", action="store_true",
                        help="split ADDRESS (a network with /prefix) into subnets for the given host counts")
    parser.add_argument("--quiz", nargs="?", type=int, const=10, metavar="N",
                        help="practice mode: answer N random subnetting questions (default 10)")
    parser.add_argument("--lang", choices=sorted(TEXT), default="en",
                        help="quiz language (en or tr)")
    args = parser.parse_args(argv)

    if args.quiz is not None:
        if args.quiz < 1:
            print("error: --quiz needs at least 1 question", file=sys.stderr)
            return 1
        run_quiz(args.quiz, args.lang)
        return 0
    if args.address is None:
        parser.error("an address is required (or use --quiz)")

    try:
        if args.vlsm:
            if not args.extra:
                raise ValueError("give at least one host count, e.g. --vlsm 192.168.10.0/24 60 30")
            print_vlsm(vlsm(args.address, [int(h) for h in args.extra]))
        else:
            if len(args.extra) > 1:
                raise ValueError("too many arguments (did you forget --vlsm?)")
            mask = args.extra[0] if args.extra else None
            print_info(subnet_info(args.address, mask))
    except ValueError as err:
        print(f"error: {err}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
