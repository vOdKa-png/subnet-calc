#!/usr/bin/env python3
"""
subnet-calc - a small IPv4 subnet calculator for CCNA practice.

Usage:
    python subnet_calc.py 192.168.1.130/26
    python subnet_calc.py 10.0.0.5 255.255.255.0
    python subnet_calc.py --vlsm 192.168.10.0/24 60 30 12 2   (VLSM)
"""

import argparse
import ipaddress
import math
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
    parser.add_argument("address", help="IP address, e.g. 192.168.1.10/24 or 192.168.1.10")
    parser.add_argument("extra", nargs="*", metavar="MASK|HOSTS",
                        help="mask if not given with / (e.g. 255.255.255.0), "
                             "or host counts when --vlsm is used")
    parser.add_argument("--vlsm", action="store_true",
                        help="split ADDRESS (a network with /prefix) into subnets for the given host counts")
    args = parser.parse_args(argv)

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
