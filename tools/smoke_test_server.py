#!/usr/bin/env python3
"""Headless smoke test for the dev server (RCON).

Validates that the Copper-Shell Tome, Thunder Tome, Holy Cross, Wreath Staff,
Ender Scepter, Holy Gold Ingot, Crimson Metal Ingot, Golden Cross, the nine 1.1.0
crowns, Void Echo, Wreath and Magic Wreath are registered, that the tomes and crowns carry their spell
containers, that the three staves are part of Iron's
#irons_spellbooks:staff tag (and not the Curios spellbook/ring tags), that the
two tomes are part of #curios:spellbook, and that the nine crowns plus both
wreaths are part of #curios:head. It also drops an amethyst shard into a
force-loaded void chunk and checks its conversion to Void Echo. Requires a
running dev server with RCON enabled:

    run/server.properties:  enable-rcon=true  rcon.port=25575  rcon.password=<your-rcon-password>
    .\\gradlew.bat runServer --offline

Usage: python tools/smoke_test_server.py --password <your-rcon-password> [--port 25575]
"""

from __future__ import annotations

import argparse
import os
import re
import socket
import struct
import sys
import time


def pack(request_id: int, packet_type: int, body: str) -> bytes:
    payload = body.encode("utf-8") + b"\x00\x00"
    return struct.pack("<iii", len(payload) + 8, request_id, packet_type) + payload


class Rcon:
    def __init__(self, host: str, port: int, password: str, timeout: float = 10.0):
        self.sock = socket.create_connection((host, port), timeout=timeout)
        self.sock.settimeout(timeout)
        self._request_id = 0
        self._send(pack(1, 3, password))
        response = self._recv()
        if response is None or response[0] == -1 or response[1] != 2:
            raise RuntimeError("RCON authentication failed")

    def _send(self, data: bytes) -> None:
        self.sock.sendall(data)

    def _recv(self):
        raw = b""
        while len(raw) < 4:
            chunk = self.sock.recv(4 - len(raw))
            if not chunk:
                return None
            raw += chunk
        (length,) = struct.unpack("<i", raw)
        body = b""
        while len(body) < length:
            chunk = self.sock.recv(length - len(body))
            if not chunk:
                return None
            body += chunk
        request_id, packet_type = struct.unpack("<ii", body[:8])
        return request_id, packet_type, body[8:-2].decode("utf-8", "replace")

    def command(self, command: str) -> str:
        self._request_id += 1
        request_id = self._request_id
        self._send(pack(request_id, 2, command))
        # The server may answer with an empty SERVERDATA_RESPONSE_VALUE before the
        # actual response; keep reading until the matching packet arrives.
        while True:
            response = self._recv()
            if response is None:
                return ""
            if response[0] == request_id:
                return response[2].strip()

    def close(self) -> None:
        self.sock.close()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=25575)
    parser.add_argument("--password", default=os.environ.get("RCON_PASSWORD", ""))
    args = parser.parse_args()
    if not args.password:
        parser.error("请用 --password 或环境变量 RCON_PASSWORD 提供 RCON 密码")

    failures: list[str] = []

    def check(name: str, ok: bool, detail: str = "") -> None:
        print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" :: {detail}" if detail else ""))
        if not ok:
            failures.append(name)

    rcon = Rcon(args.host, args.port, args.password)
    try:
        print(rcon.command("gamerule sendCommandFeedback true"))

        # 1) both tomes exist with the right spell-slot counts
        for item_id, display_name, slots in (
            ("copper_tome", "Copper-Shell Tome", 6),
            ("thunder_spell_book", "Thunder Tome", 10),
        ):
            out = rcon.command(
                'summon minecraft:item ~ ~ ~ '
                '{Item:{id:"irons_spells_addenda:' + item_id + '",count:1},PickupDelay:32767}'
            )
            check(f"summon {item_id}", "Summoned" in out, out)
            out = rcon.command('data get entity @e[type=minecraft:item,limit=1,sort=nearest] Item')
            check(f"{item_id}: display name", display_name in out, out[:300])
            check(f"{item_id}: maxSpells == {slots}", f"maxSpells: {slots}" in out, out[:300])
            rcon.command("kill @e[type=minecraft:item]")

        # 1b) the nine 1.1.0 crowns are head curios with one spell slot
        for item_id, display_name in (
            ("gleaming_gold_crown", "Gleaming Gold Crown"),
            ("ember_crown", "Ember Crown"),
            ("frost_crown", "Frost Crown"),
            ("sylvan_crown", "Sylvan Crown"),
            ("thunder_crown", "Thunder Crown"),
            ("holy_gold_crown", "Holy Gold Crown"),
            ("evoker_crown", "Evoker Crown"),
            ("watcher_crown", "Watcher Crown"),
            ("fallen_angel_crown", "Fallen Angel Crown"),
        ):
            out = rcon.command(
                'summon minecraft:item ~ ~ ~ '
                '{Item:{id:"irons_spells_addenda:' + item_id + '",count:1},PickupDelay:32767}'
            )
            check(f"summon {item_id}", "Summoned" in out, out)
            out = rcon.command('data get entity @e[type=minecraft:item,limit=1,sort=nearest] Item')
            check(f"{item_id}: display name", display_name in out, out[:300])
            check(f"{item_id}: maxSpells == 1", "maxSpells: 1" in out, out[:300])
            rcon.command("kill @e[type=minecraft:item]")

        # 1c) Void Echo is registered, and a stack of amethyst shards that falls
        #     into the void becomes Void Echo (count preserved, weightless, rising).
        out = rcon.command(
            'summon minecraft:item ~ ~ ~ '
            '{Item:{id:"irons_spells_addenda:void_echo",count:1},PickupDelay:32767}'
        )
        check("summon void_echo", "Summoned" in out, out)
        out = rcon.command('data get entity @e[type=minecraft:item,limit=1,sort=nearest] Item')
        check("void_echo: display name", "Void Echo" in out, out[:300])
        rcon.command("kill @e[type=minecraft:item]")

        rcon.command("forceload add ~ ~")
        out = rcon.command(
            'summon minecraft:item ~ -90 ~ '
            '{Item:{id:"minecraft:amethyst_shard",count:3},PickupDelay:32767}'
        )
        check("summon amethyst_shard below the void", "Summoned" in out, out)
        time.sleep(1.5)
        out = rcon.command('data get entity @e[type=minecraft:item,limit=1,sort=nearest]')
        check("void_echo: amethyst shard converts in the void",
              "irons_spells_addenda:void_echo" in out, out[:300])
        check("void_echo: conversion keeps the stack count", "count: 3" in out, out[:300])
        check("void_echo: converted echo has no gravity", "NoGravity: 1b" in out, out[:300])
        motion = re.search(r"Motion: \[0\.0d, ([0-9.eE+-]+)d, 0\.0d\]", out)
        check("void_echo: converted echo rises",
              motion is not None and float(motion.group(1)) > 0.0, out[:300])
        rcon.command("kill @e[type=minecraft:item]")
        rcon.command("forceload remove ~ ~")

        # 2) the Holy Cross is a staff: registered, named, and without a spell container
        out = rcon.command(
            'summon minecraft:item ~ ~ ~ '
            '{Item:{id:"irons_spells_addenda:holy_cross",count:1},PickupDelay:32767}'
        )
        check("summon holy_cross", "Summoned" in out, out)
        out = rcon.command('data get entity @e[type=minecraft:item,limit=1,sort=nearest] Item')
        check("holy_cross: display name", "Holy Cross" in out, out[:300])
        check("holy_cross: has no spell container", "spell_container" not in out, out[:300])
        rcon.command("kill @e[type=minecraft:item]")

        # 3) the 0.2.1 materials / 0.2.2 wreaths / 0.3.0 staff are registered
        for item_id, display_name in (
            ("holy_gold_ingot", "Holy Gold Ingot"),
            ("crimson_metal_ingot", "Crimson Metal Ingot"),
            ("golden_cross", "Golden Cross"),
            ("wreath", "Wreath"),
            ("magic_wreath", "Magic Wreath"),
            ("wreath_staff", "Wreath Staff"),
            ("ender_scepter", "Ender Scepter"),
        ):
            out = rcon.command(
                'summon minecraft:item ~ ~ ~ '
                '{Item:{id:"irons_spells_addenda:' + item_id + '",count:1},PickupDelay:32767}'
            )
            check(f"summon {item_id}", "Summoned" in out, out)
            out = rcon.command('data get entity @e[type=minecraft:item,limit=1,sort=nearest] Item')
            check(f"{item_id}: display name", display_name in out, out[:300])
            check(f"{item_id}: has no spell container", "spell_container" not in out, out[:300])
            rcon.command("kill @e[type=minecraft:item]")

        # 4) both tomes are part of #curios:spellbook
        rcon.command("setblock ~ ~1 ~ minecraft:air")
        out = rcon.command("setblock ~ ~1 ~ minecraft:chest")
        check("place test chest", "Changed the block" in out, out)
        for item_id, slot in (("copper_tome", 0), ("thunder_spell_book", 1)):
            rcon.command(
                f"item replace block ~ ~1 ~ container.{slot} with irons_spells_addenda:{item_id}"
            )
            out = rcon.command(
                f"execute if items block ~ ~1 ~ container.{slot} #curios:spellbook "
                "run data get block ~ ~1 ~ Items[" + str(slot) + "].id"
            )
            check(f"{item_id} is in #curios:spellbook", f"irons_spells_addenda:{item_id}" in out, out)
            out = rcon.command(
                f"execute if items block ~ ~1 ~ container.{slot} #curios:ring "
                "run data get block ~ ~1 ~ Items[" + str(slot) + "].id"
            )
            check(f"{item_id} is not in #curios:ring", f"irons_spells_addenda:{item_id}" not in out, out)

        # 5) the nine crowns and both wreaths are part of #curios:head
        for item_id, slot in (
            ("gleaming_gold_crown", 7),
            ("ember_crown", 8),
            ("frost_crown", 9),
            ("sylvan_crown", 10),
            ("thunder_crown", 11),
            ("holy_gold_crown", 12),
            ("evoker_crown", 13),
            ("watcher_crown", 14),
            ("fallen_angel_crown", 15),
            ("wreath", 3),
            ("magic_wreath", 4),
        ):
            rcon.command(
                f"item replace block ~ ~1 ~ container.{slot} with irons_spells_addenda:{item_id}"
            )
            out = rcon.command(
                f"execute if items block ~ ~1 ~ container.{slot} #curios:head"
            )
            check(f"{item_id} is in #curios:head", "Test passed" in out, out)

        # 6) both staves belong to Iron's staff tag, not the spellbook/ring tags
        for slot, item_id in ((2, "holy_cross"), (5, "wreath_staff"), (6, "ender_scepter")):
            rcon.command(f"item replace block ~ ~1 ~ container.{slot} with irons_spells_addenda:{item_id}")
            for tag, expected in (("#irons_spellbooks:staff", True),
                                  ("#curios:spellbook", False),
                                  ("#curios:ring", False)):
                out = rcon.command(
                    f"execute if items block ~ ~1 ~ container.{slot} {tag} "
                    f"run data get block ~ ~1 ~ Items[{slot}].id"
                )
                is_member = f"irons_spells_addenda:{item_id}" in out
                check(f"{item_id} {'is' if expected else 'is not'} in {tag}", is_member == expected, out)

        # 7) note: the recipes themselves are validated from the datapack load log
        #    ("Loaded 1529 recipes" / no parse errors) and by the recipe-match probe,
        #    see README.
    finally:
        rcon.close()

    print()
    if failures:
        print(f"{len(failures)} check(s) failed: {', '.join(failures)}")
        return 1
    print("All smoke checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
