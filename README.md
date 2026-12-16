# subnet-calc

**English** | [Türkçe](README.tr.md)

A small IPv4 subnet calculator I wrote while studying for **CCNA 200-301**.
It uses only the Python standard library, so there is nothing to install.

## Features

- Network, broadcast, first/last host and usable host count
- Subnet mask, wildcard mask (handy for ACLs and OSPF)
- Binary view of the address and the mask
- Classful class (A/B/C/D/E) and private/public check
- **VLSM**: split a network into subnets for a list of host counts, largest first
- Handles the edge cases: `/30`, `/31` (point-to-point, RFC 3021) and `/32`
- **Quiz mode**: random subnetting questions with the right answer and a hint when you miss. English and Turkish.

## Usage

```bash
python subnet_calc.py 192.168.1.130/26
python subnet_calc.py 10.0.0.5 255.255.255.0
python subnet_calc.py --vlsm 192.168.10.0/24 60 30 12 2
python subnet_calc.py --quiz 10              # add --lang tr for Turkish
```

Example output:

```
Address         : 192.168.1.130
Network         : 192.168.1.128/26
Subnet mask     : 255.255.255.192
Wildcard mask   : 0.0.0.63
Broadcast       : 192.168.1.191
First host      : 192.168.1.129
Last host       : 192.168.1.190
Usable hosts    : 62
Total addresses : 64
Class           : C
Private         : yes
Binary address  : 11000000.10101000.00000001.10000010
Binary mask     : 11111111.11111111.11111111.11000000
```

VLSM:

```
 Need  Subnet             Mask             Range                             Broadcast
--------------------------------------------------------------------------------------------
   60  192.168.10.0/26    255.255.255.192  192.168.10.1 - 192.168.10.62      192.168.10.63
   30  192.168.10.64/27   255.255.255.224  192.168.10.65 - 192.168.10.94     192.168.10.95
   12  192.168.10.96/28   255.255.255.240  192.168.10.97 - 192.168.10.110    192.168.10.111
    2  192.168.10.112/30  255.255.255.252  192.168.10.113 - 192.168.10.114   192.168.10.115
```

Quiz:

```
Subnetting quiz - 10 questions. Type 'q' to quit.

[1/10] What is the network address of 10.79.81.11/22? 10.79.80.0
Correct!

[2/10] What is the prefix length (CIDR) of mask 255.255.255.252? 29
Wrong. The answer is 30.
Hint: 30 ones followed by 2 zeros.
```

Questions use random private (RFC 1918) addresses with prefixes from /16 to /30 and cover
network, broadcast, first/last host, host count, mask, prefix and wildcard.

## Tests

```bash
python -m unittest -v
```

## Ideas for later

- IPv6 support
- Summarization (route aggregation) of several networks
