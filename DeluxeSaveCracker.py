import base64
import binascii
import gzip
import hashlib
import json
import os
import re
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk
import zlib

AIRLOADER_XOR_KEY = "sassasdio"
AIRLOADER_SAVE_PREFIX = "save"
AIRLOADER_KEVE_STR = "keve"

DELUXE_TOWERS = [
    "DartMonkey", "TackTower", "SniperMonkey", "BoomerangThrower",
    "NinjaMonkey", "BombTower", "IceTower", "GlueGunner",
    "MonkeyBuccaneer", "MonkeyAce", "SuperMonkey", "MonkeyApprentice",
    "MonkeyVillage", "BananaFarm", "MortarTower", "DartlingGun",
    "SpikeFactory", "Engineer", "Bloonchipper",
]

DELUXE_AGENTS = [
    "TribalTurtle", "BloonsdayDevice", "Meerkat", "BloonberryBush",
    "Beekeeper", "AngrySquirrel", "SuperMonkeyStorm", "Pontoon",
    "PortableLake", "MadSnowman", "MonkeyFarmer", "WatermelonSpitter",
]

DELUXE_PRO_AGENTS = [f"{a}Pro" for a in DELUXE_AGENTS]

DELUXE_PREMIUMS = [
    "TripleLives",
    "DoubleRanga",
    "Dreadnought",
    "SplodeyDarts",
    "BiggerBeacons",
    "MonkeyTycoon",
    "HealthyBananas",
    "BigBloonSabotage",
    "HotterCooldown",
    "TinyTornadoes",
    "GrilledPineapples",
    "TackAwesomizer",
]

# Extracted from levelDefs.zip *Def.as entries (excluding LevelDef, PathSwitchAnimationDef,
# Art/Dead/Map/Mask/Terrain/Water/Cracks/Obstacles/Behaviour/RoundStart/StartTile/class_*),
# plus additional requested track IDs.
DELUXE_TRACKS = [
    "AlpineLake",
    "AntHill",
    "Archipelago",
    "Ascension",
    "AssemblyLine",
    "BananaFactory",
    "Beach",
    "Beach2",
    "Beach3",
    "BeeHive",
    "BirthdayCake",
    "BloonCircles",
    "Bloonhenge",
    "BloonHengePillars",
    "Bloontonium",
    "BlueLaser",
    "BrickWall",
    "Canyon",
    "Castle",
    "CircuitBoard",
    "Clifftop",
    "Clouds",
    "CountryRoad",
    "DaiseyChain",
    "Desert",
    "Desert2",
    "Desert3",
    "DirectAssault",
    "DirtRaceway",
    "DNATest",
    "Dockside",
    "Dollar",
    "DragStrip",
    "Factory",
    "Firecracker",
    "Fireworks",
    "Forest",
    "Forest2",
    "Forest3",
    "FrozenOver",
    "GoBananas",
    "Grasslands",
    "GrassyRoad",
    "GreatSwitch",
    "HauntedSwamp",
    "HighTech",
    "IceFlow",
    "InterDimensional",
    "Jungle",
    "LavaFields",
    "LavaStream1",
    "LavaStream2",
    "LavaStream3",
    "LightningScar",
    "MainStreet",
    "Maze",
    "MilitaryBase",
    "MonkeyHeart",
    "MonkeyLane",
    "Moon1",
    "Moon2",
    "Moon3",
    "MountMagma",
    "MuddyRoad",
    "OceanRoad",
    "OldTimeRoad",
    "OnTheClock",
    "OriginalTrack",
    "Park",
    "Pipes",
    "PoolTable",
    "ProtectMonkeyVillage",
    "PumpkinPatch",
    "QuadBiking1",
    "QuadBiking2",
    "QuadBiking3",
    "Racing",
    "Racing2",
    "Racing3",
    "RailTrack",
    "Rink",
    "RinkRevenge",
    "RiverBed",
    "Riverbed",
    "Runway",
    "SantasWorkshop",
    "ScorchedEarth",
    "SkyRoad",
    "Slalom",
    "SnakeRiver",
    "Snow",
    "Snow2",
    "Snow3",
    "SpaceTruckin",
    "SpaceTrucking",
    "Spider",
    "SweetTooth",
    "Tap",
    "TarPits",
    "TheEye",
    "TheGreatDivide",
    "3TimesAround",
    "ThreeTimesAround",
    "TreeTops",
    "Tunnels",
    "Undersea1",
    "Undersea2",
    "Undersea3",
    "Volcano",
    "WhiteMoab",
    "WorldTour",
    "ZFactor",
]

XP_GATES = [
    0, 500, 1250, 2500, 4500, 7500, 12000, 18000, 26000, 36000,
    50000, 68000, 90000, 118000, 152000, 195000, 245000, 305000, 375000, 460000,
    560000, 680000, 820000, 980000, 1170000, 1390000, 1640000, 1920000, 2240000, 2600000,
    3000000, 3450000, 3950000, 4500000, 5100000, 5800000, 6600000, 7500000, 8500000,
]

AS3_ITEM_TYPES = {
    "towerXP": ("profile::TowerXP", "profile::TowerXP"),
    "inventory": ("profile::InventoryCount", "profile::InventoryCount"),
    "agentProgresses": ("profile::AgentProgress", "profile::AgentProgress"),
    "premiums": ("profile::PremiumDef", "profile::PremiumDef"),
    "trackMedals": ("profile::TrackMedalDef", "profile::TrackMedalDef"),
    "achievments__": ("profile::Achievment", "profile::Achievment"),
    "challengesCompleted_v1": ("profile::ChallengeCompleted", "profile::ChallengeCompleted"),
    "trackRecords": ("profile::TrackRecord", "profile::TrackRecord"),
}


def compute_sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def compute_rank(xp: int) -> int:
    r = 0
    while r < len(XP_GATES) and xp >= XP_GATES[r]:
        r += 1
    return r


def create_demo_profile() -> dict:
    return {
        "objectType": "profile::Profile",
        "name": "DeluxeVeteran",
        "xp": 1250000,
        "monkeyMoney": 45000,
        "version": 1,
        "towerXP": [],
        "unlockedTowers": [],
        "inventory": [],
        "agentProgresses": [],
        "proAgents": [],
        "trackMedals": [],
        "premiums": [],
        "specialties": {},
    }


PROFILE_ALLOWED_KEYS = {
    "objectType",
    "xp",
    "monkeyMoney",
    "version",
    "towerXP",
    "inventory",
    "trackMedals",
    "viewedTips",
    "premiums",
    "specialties",
    "saveState",
    "tipsOn",
    "challengesCompleted",
    "challengesCompleted_v1",
    "missionsCompleted",
    "agentProgresses",
    "viewedNews",
    "bgmOn",
    "sfxOn",
    "trackRecords",
    "achievments__",
    "lastChectClaim",
    "welcomeViewed",
    "name",
}


def _is_as3_vector(val) -> bool:
    return (
        isinstance(val, dict)
        and str(val.get("objectType", "")).startswith("__AS3__.vec::Vector.<")
        and isinstance(val.get("data"), list)
    )


def _as3_vec(elem_type: str, items: list) -> dict:
    return {
        "objectType": f"__AS3__.vec::Vector.<{elem_type}>",
        "data": items,
    }


def _extract_vec_list(val) -> list:
    if _is_as3_vector(val):
        return list(val["data"])
    if isinstance(val, list):
        return list(val)
    return []


def _is_valid_save_state(val) -> bool:
    return isinstance(val, dict) and len(val) > 0


def sanitize_profile(p: dict) -> dict:
    """Remove any save-data keys that do not exist on ActionScript Profile.as."""
    if not isinstance(p, dict):
        return p
    removed = [k for k in list(p.keys()) if k not in PROFILE_ALLOWED_KEYS]
    for k in removed:
        del p[k]

    if "saveState" in p and not _is_valid_save_state(p["saveState"]):
        p["saveState"] = None
    if int(p.get("version") or 0) <= 0:
        p["version"] = 1

    prem_raw = p.get("premiums")
    prem_items = _extract_vec_list(prem_raw)
    if prem_items or isinstance(prem_raw, (list, dict)):
        cleaned_prems = []
        for item in prem_items:
            if isinstance(item, dict):
                pid = item.get("id")
                if pid in DELUXE_PREMIUMS:
                    cleaned_prems.append(item)
            elif isinstance(item, str) and item in DELUXE_PREMIUMS:
                cleaned_prems.append(item)
        p["premiums"] = (
            _as3_vec("profile::PremiumDef", cleaned_prems)
            if _is_as3_vector(prem_raw)
            else cleaned_prems
        )

    inv_raw = p.get("inventory")
    inv_items = _extract_vec_list(inv_raw)
    if inv_items or isinstance(inv_raw, (list, dict)):
        cleaned_inv = [
            x
            for x in inv_items
            if not (
                isinstance(x, dict)
                and (
                    str(x.get("id", "")).endswith("_Pro")
                    or str(x.get("id", "")) in DELUXE_PRO_AGENTS
                )
            )
        ]
        p["inventory"] = (
            _as3_vec("profile::InventoryCount", cleaned_inv)
            if _is_as3_vector(inv_raw)
            else cleaned_inv
        )

    return p


def ensure_object_helper_schema(p: dict) -> dict:
    """Ensure every AS3 Vector and nested object satisfies ObjectHelper.deserializeObject."""
    if not isinstance(p, dict):
        return p

    p = sanitize_profile(p)
    p["objectType"] = "profile::Profile"

    for field, (elem_type, item_obj_type) in AS3_ITEM_TYPES.items():
        raw = p.get(field)
        items = _extract_vec_list(raw)
        normalized = []
        for entry in items:
            if isinstance(entry, dict):
                item = dict(entry)
                item["objectType"] = item_obj_type
                if field == "trackRecords" and isinstance(item.get("modeRecords"), dict):
                    mr = dict(item["modeRecords"])
                    mr["objectType"] = "__AS3__.vec::Vector.<profile::ModeRecord>"
                    mr_data = []
                    for m in _extract_vec_list(mr.get("data")):
                        if isinstance(m, dict):
                            m_copy = dict(m)
                            m_copy["objectType"] = "profile::ModeRecord"
                            mr_data.append(m_copy)
                    mr["data"] = mr_data
                    item["modeRecords"] = mr
                normalized.append(item)
            else:
                normalized.append(entry)
        p[field] = _as3_vec(elem_type, normalized)

    for field, elem_type in [
        ("viewedTips", "int"),
        ("viewedNews", "int"),
        ("missionsCompleted", "String"),
        ("challengesCompleted", "String"),
    ]:
        p[field] = _as3_vec(elem_type, _extract_vec_list(p.get(field)))

    spec = p.get("specialties")
    if isinstance(spec, dict):
        spec_copy = dict(spec)
        spec_copy["objectType"] = "profile::SpecialtySaveDef"
        purch_items = []
        for u in _extract_vec_list(spec_copy.get("specialtiesPurchased")):
            if isinstance(u, dict):
                u_copy = dict(u)
                u_copy["objectType"] = "profile::SpecialtyUnlock"
                purch_items.append(u_copy)
        spec_copy["specialtiesPurchased"] = _as3_vec("profile::SpecialtyUnlock", purch_items)
        p["specialties"] = spec_copy

    return p


def apply_max_profile_as3(p: dict) -> dict:
    """Hybridize max profile with AS3 IDs while preserving existing container shapes."""
    if not isinstance(p, dict):
        return p

    use_as3_vectors = (
        _is_as3_vector(p.get("towerXP"))
        or _is_as3_vector(p.get("inventory"))
        or _is_as3_vector(p.get("agentProgresses"))
        or _is_as3_vector(p.get("premiums"))
        or _is_as3_vector(p.get("trackMedals"))
        or _is_as3_vector(p.get("specialties"))
        or (isinstance(p.get("specialties"), dict) and "objectType" in p.get("specialties", {}))
    )

    p["xp"] = max(int(p.get("xp") or 0), 999999999)
    p["monkeyMoney"] = max(int(p.get("monkeyMoney") or 0), 250000)
    p["version"] = max(int(p.get("version") or 0), 1)
    p["welcomeViewed"] = True
    p["tipsOn"] = True
    if "bgmOn" not in p:
        p["bgmOn"] = True
    if "sfxOn" not in p:
        p["sfxOn"] = True

    tower_items = _extract_vec_list(p.get("towerXP"))
    tower_map = {}
    for entry in tower_items:
        if isinstance(entry, dict) and entry.get("id"):
            entry["xp"] = max(int(entry.get("xp") or 0), 999999)
            if use_as3_vectors:
                entry["objectType"] = "profile::TowerXP"
            tower_map[entry["id"]] = entry
    for tid in DELUXE_TOWERS:
        if tid not in tower_map:
            item = {"id": tid, "xp": 999999}
            if use_as3_vectors:
                item["objectType"] = "profile::TowerXP"
            tower_map[tid] = item
    merged_towers = list(tower_map.values())
    p["towerXP"] = _as3_vec("profile::TowerXP", merged_towers) if use_as3_vectors else merged_towers

    inv_items = [
        x
        for x in _extract_vec_list(p.get("inventory"))
        if not (
            isinstance(x, dict)
            and (
                str(x.get("id", "")).endswith("_Pro")
                or str(x.get("id", "")) in DELUXE_PRO_AGENTS
            )
        )
    ]
    inv_map = {}
    for item in inv_items:
        if isinstance(item, dict) and item.get("id"):
            item["count"] = max(int(item.get("count") or 0), 99)
            if use_as3_vectors:
                item["objectType"] = "profile::InventoryCount"
            inv_map[item["id"]] = item

    prog_items = _extract_vec_list(p.get("agentProgresses"))
    prog_map = {}
    for prog in prog_items:
        if isinstance(prog, dict) and prog.get("id"):
            prog["usageCount"] = max(int(prog.get("usageCount") or 0), 9999)
            if use_as3_vectors:
                prog["objectType"] = "profile::AgentProgress"
            prog_map[prog["id"]] = prog

    for aid in DELUXE_AGENTS:
        if aid not in inv_map:
            entry = {"id": aid, "count": 99}
            if use_as3_vectors:
                entry["objectType"] = "profile::InventoryCount"
            inv_map[aid] = entry
        if aid not in prog_map:
            entry = {"id": aid, "usageCount": 9999}
            if use_as3_vectors:
                entry["objectType"] = "profile::AgentProgress"
            prog_map[aid] = entry

    merged_inv = list(inv_map.values())
    merged_progs = list(prog_map.values())
    p["inventory"] = _as3_vec("profile::InventoryCount", merged_inv) if use_as3_vectors else merged_inv
    p["agentProgresses"] = _as3_vec("profile::AgentProgress", merged_progs) if use_as3_vectors else merged_progs

    prem_items = _extract_vec_list(p.get("premiums"))
    prem_map = {}
    for item in prem_items:
        if isinstance(item, dict) and item.get("id") in DELUXE_PREMIUMS:
            item["isOn"] = True
            if use_as3_vectors:
                item["objectType"] = "profile::PremiumDef"
            prem_map[item["id"]] = item
        elif isinstance(item, str) and item in DELUXE_PREMIUMS:
            entry = {"id": item, "isOn": True}
            if use_as3_vectors:
                entry["objectType"] = "profile::PremiumDef"
            prem_map[item] = entry
    for prem_id in DELUXE_PREMIUMS:
        if prem_id not in prem_map:
            entry = {"id": prem_id, "isOn": True}
            if use_as3_vectors:
                entry["objectType"] = "profile::PremiumDef"
            prem_map[prem_id] = entry
    merged_prems = list(prem_map.values())
    p["premiums"] = _as3_vec("profile::PremiumDef", merged_prems) if use_as3_vectors else merged_prems

    medal_items = _extract_vec_list(p.get("trackMedals"))
    medal_map = {}
    for entry in medal_items:
        if isinstance(entry, dict) and entry.get("track"):
            key = (
                str(entry["track"]),
                int(entry.get("mode", 0) or 0),
                bool(entry.get("reverse", False)),
            )
            item = dict(entry)
            item["track"] = key[0]
            item["mode"] = key[1]
            item["reverse"] = key[2]
            if use_as3_vectors:
                item["objectType"] = "profile::TrackMedalDef"
            medal_map[key] = item

    for track_id in DELUXE_TRACKS:
        for mode in (0, 1, 2):
            for reverse in (False, True):
                key = (track_id, mode, reverse)
                if key not in medal_map:
                    entry = {
                        "track": track_id,
                        "mode": mode,
                        "reverse": reverse,
                    }
                    if use_as3_vectors:
                        entry["objectType"] = "profile::TrackMedalDef"
                    medal_map[key] = entry

    merged_medals = list(medal_map.values())
    p["trackMedals"] = (
        _as3_vec("profile::TrackMedalDef", merged_medals)
        if use_as3_vectors
        else merged_medals
    )

    if isinstance(p.get("specialties"), dict) and "objectType" in p["specialties"]:
        spec = p["specialties"]
        spec["objectType"] = "profile::SpecialtySaveDef"
        spec["landPurchased"] = True
        if "specialtyActive" not in spec:
            spec["specialtyActive"] = 3
        purch_list = _extract_vec_list(spec.get("specialtiesPurchased"))
        purch_map = {}
        for u in purch_list:
            if isinstance(u, dict) and "id" in u:
                u["objectType"] = "profile::SpecialtyUnlock"
                u["unlockLevel"] = max(int(u.get("unlockLevel") or 0), 3)
                purch_map[u["id"]] = u
        for sid in range(19):
            if sid not in purch_map:
                purch_map[sid] = {
                    "objectType": "profile::SpecialtyUnlock",
                    "id": sid,
                    "unlockLevel": 3,
                }
        spec["specialtiesPurchased"] = _as3_vec(
            "profile::SpecialtyUnlock", list(purch_map.values())
        )

    return ensure_object_helper_schema(p)


def parse_xor_key(key_str: str):
    s = (key_str or "").strip()
    if not s:
        return None
    if re.fullmatch(r"0x[0-9a-fA-F]+", s):
        return bytes([int(s, 16) & 0xFF])
    return s.encode("utf-8")


def apply_xor(data: bytes, key_bytes) -> bytes:
    if not key_bytes:
        return data
    klen = len(key_bytes)
    return bytes(b ^ key_bytes[i % klen] for i, b in enumerate(data))


def strip_read_utf_prefix(data: bytes):
    if not data or len(data) < 3:
        return data.decode("utf-8", errors="replace"), False
    text = data.decode("utf-8", errors="replace").lstrip("\ufeff").lstrip()
    if text.startswith("{") or text.startswith("["):
        return text, False
    utf_len = (data[0] << 8) | data[1]
    if 0 < utf_len and 2 + utf_len <= len(data):
        inner = data[2 : 2 + utf_len].decode("utf-8", errors="replace").lstrip("\ufeff").lstrip()
        if inner.startswith("{") or inner.startswith("["):
            return inner, True
    return text, False


def deflate_raw_compress(data: bytes) -> bytes:
    comp = zlib.compressobj(level=6, method=zlib.DEFLATED, wbits=-15)
    return comp.compress(data) + comp.flush()


def zlib_compress(data: bytes) -> bytes:
    return zlib.compress(data, level=6)


def deflate_raw_decompress(data: bytes) -> bytes:
    decomp = zlib.decompressobj(wbits=-15)
    out = decomp.decompress(data) + decomp.flush()
    if not decomp.eof and len(out) == 0:
        raise zlib.error("Incomplete raw deflate stream")
    return out


def pack_airloader_save(
    profile_obj: dict,
    key_str: str = AIRLOADER_XOR_KEY,
    use_read_utf: bool = True,
    compact_json: bool = False,
):
    json_str = (
        json.dumps(profile_obj, separators=(",", ":"))
        if compact_json
        else json.dumps(profile_obj, indent="\t")
    )
    utf_bytes = json_str.encode("utf-8")
    framed = False
    if use_read_utf and len(utf_bytes) <= 0xFFFF:
        payload = bytes([(len(utf_bytes) >> 8) & 0xFF, len(utf_bytes) & 0xFF]) + utf_bytes
        framed = True
    else:
        payload = utf_bytes
    deflated = deflate_raw_compress(payload)
    clean_key = (key_str or AIRLOADER_XOR_KEY).strip()
    key_bytes = parse_xor_key(clean_key) or AIRLOADER_XOR_KEY.encode("utf-8")
    encrypted = apply_xor(deflated, key_bytes)
    return encrypted, framed, len(deflated), clean_key


def try_decompress_all(data: bytes):
    attempts = [
        ("deflate", lambda b: zlib.decompress(b)),
        ("gzip", lambda b: gzip.decompress(b)),
        ("deflate-raw", lambda b: deflate_raw_decompress(b)),
    ]
    for name, fn in attempts:
        try:
            inflated = fn(data)
            if inflated:
                return name, inflated
        except Exception:
            continue
    return None, None


def hex_to_bytes(text: str):
    clean = re.sub(r"[^0-9a-fA-F]", "", text)
    if len(clean) < 2 or len(clean) % 2 != 0:
        return None
    try:
        return bytes.fromhex(clean)
    except ValueError:
        return None


def format_hex_dump(data: bytes, max_bytes: int = 1024) -> str:
    if not data:
        return "No raw bytes loaded."
    limit = min(len(data), max_bytes)
    lines = []
    for offset in range(0, limit, 16):
        chunk = data[offset : offset + 16]
        hex_parts = [f"{b:02X}" for b in chunk]
        asc_parts = [chr(b) if 32 <= b <= 126 else "." for b in chunk]
        left = " ".join(hex_parts[:8])
        right = " ".join(hex_parts[8:])
        lines.append(f"{offset:08X}  {left:<23}  {right:<23}  |{''.join(asc_parts)}|")
    return "\n".join(lines)


def attempt_auto_decode(raw_bytes: bytes, xor_key_str: str = "") -> dict:
    steps = []
    working = bytes(raw_bytes)
    key_bytes = parse_xor_key(xor_key_str)
    if key_bytes:
        working = apply_xor(working, key_bytes)
        steps.append(f"XOR({xor_key_str})")

    as_text = working.decode("utf-8", errors="replace").lstrip("\ufeff").strip()
    if as_text.startswith("{") or as_text.startswith("["):
        try:
            parsed = json.loads(re.sub(r"\bInfinity\b", "0", as_text))
            return {
                "ok": True,
                "format": "JSON",
                "text": json.dumps(parsed, indent=2),
                "json": parsed,
                "steps": steps + ["Parsed JSON"],
            }
        except Exception:
            pass

    compact = re.sub(r"\s+", "", as_text)
    if re.fullmatch(r"[A-Za-z0-9+/=]{8,}", compact):
        try:
            decoded_b64 = base64.b64decode(compact, validate=False)
            if decoded_b64:
                working = decoded_b64
                steps.append(f"Base64({len(decoded_b64)}B)")
                if key_bytes:
                    working = apply_xor(working, key_bytes)
                    steps.append("Post-B64 XOR")
        except (binascii.Error, ValueError):
            pass
    else:
        decoded_hex = hex_to_bytes(as_text)
        if decoded_hex:
            working = decoded_hex
            steps.append(f"Hex({len(decoded_hex)}B)")

    fmt, inflated = try_decompress_all(working)
    if inflated is not None:
        inner_text, had_prefix = strip_read_utf_prefix(inflated)
        steps.append(f"Inflate({fmt})->{len(inflated)}B" + (" [readUTF]" if had_prefix else ""))
        parsed = None
        if inner_text.startswith("{") or inner_text.startswith("["):
            try:
                parsed = json.loads(re.sub(r"\bInfinity\b", "0", inner_text))
                steps.append("Parsed JSON")
            except Exception:
                pass
        return {
            "ok": True,
            "format": f"Zlib/Base64 JSON ({fmt})" if parsed else f"Inflated ({fmt})",
            "text": json.dumps(parsed, indent=2) if parsed else inner_text,
            "json": parsed,
            "steps": steps,
        }

    if not key_bytes:
        air_xored = apply_xor(bytes(raw_bytes), AIRLOADER_XOR_KEY.encode("utf-8"))
        fmt, inflated = try_decompress_all(air_xored)
        if inflated is not None:
            inner_text, had_prefix = strip_read_utf_prefix(inflated)
            air_steps = steps + [
                f"AirLoader XOR({AIRLOADER_XOR_KEY})",
                f"Inflate({fmt})->{len(inflated)}B" + (" [readUTF]" if had_prefix else ""),
            ]
            parsed = None
            if inner_text.startswith("{") or inner_text.startswith("["):
                try:
                    parsed = json.loads(re.sub(r"\bInfinity\b", "0", inner_text))
                    air_steps.append("Parsed JSON")
                except Exception:
                    pass
            return {
                "ok": True,
                "format": "AirLoader XOR+Deflate JSON" if parsed else "AirLoader XOR+Deflate",
                "text": json.dumps(parsed, indent=2) if parsed else inner_text,
                "json": parsed,
                "steps": air_steps,
            }

    return {
        "ok": False,
        "format": "Encrypted / Unknown",
        "text": working.decode("utf-8", errors="replace"),
        "json": None,
        "steps": steps + ["No matching stream"],
    }


def build_unblock_ps1(filename: str) -> str:
    safe_name = str(filename or "save-1").replace("'", "''")
    lines = [
        "$ErrorActionPreference = 'Stop'",
        f"$target = Join-Path (Get-Location) '{safe_name}'",
        "if (-not (Test-Path -LiteralPath $target)) {",
        f"  $dl = Join-Path $env:USERPROFILE 'Downloads\\{safe_name}'",
        "  if (Test-Path -LiteralPath $dl) { $target = $dl }",
        "}",
        "Unblock-File -LiteralPath $target -ErrorAction SilentlyContinue",
        'cmd /c (`"`"$target:Zone.Identifier`"`") > $null 2>&1',
        'Write-Host "Unblocked: $target"',
    ]
    return "\r\n".join(lines)


class BTD5EditorApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("BTD5 Deluxe Profile Editor v2.5.6 (Python GUI)")
        self.geometry("1120x820")
        self.configure(bg="#0f172a")

        self.xp_locked = True
        self.lsm_lock_var = tk.BooleanVar(value=True)
        self.lsm_save_block_var = tk.BooleanVar(value=False)
        self.lsm_var148_var = tk.BooleanVar(value=False)
        self.current_index_var = tk.IntVar(value=0)

        self.read_utf_var = tk.BooleanVar(value=True)
        self.compact_json_var = tk.BooleanVar(value=False)

        self.name_var = tk.StringVar(value="DeluxeVeteran")
        self.xp_var = tk.StringVar(value="1250000")
        self.mm_var = tk.StringVar(value="45000")
        self.xor_key_var = tk.StringVar(value="")
        self.rank_var = tk.StringVar(value="Rank 1")
        self.xp_lock_status_var = tk.StringVar(value="Active")
        self.file_meta_var = tk.StringVar(
            value="No external file uploaded yet — editing active in-memory profile."
        )
        self.status_var = tk.StringVar(value="Ready.")

        self.profile = create_demo_profile()
        self.raw_bytes = None
        self.original_raw_bytes = None
        self.original_sha256 = None
        self.original_profile_snapshot = None
        self.upload_had_read_utf = True
        self.hex_visible = False

        self._build_ui()
        self.render_all()

    def _record_uploaded_baseline(self, data: bytes, decoded_ok: bool, steps: list):
        self.raw_bytes = data
        self.original_raw_bytes = data
        self.original_sha256 = compute_sha256(data)
        self.original_profile_snapshot = (
            json.dumps(self.profile, sort_keys=True) if decoded_ok else None
        )
        had_utf = any("[readUTF]" in s for s in (steps or []))
        self.upload_had_read_utf = had_utf
        self.read_utf_var.set(had_utf)

    def _build_ui(self):
        top = tk.Frame(self, bg="#1e293b", padx=12, pady=10)
        top.pack(fill="x")

        tk.Label(
            top,
            text="BTD5 Deluxe Profile Editor",
            fg="#f8fafc",
            bg="#1e293b",
            font=("Segoe UI", 14, "bold"),
        ).pack(side="left")

        btns = tk.Frame(top, bg="#1e293b")
        btns.pack(side="right")
        for text, cmd in [
            ("Upload Save", self.upload_save),
            ("Paste Data", self.open_paste_dialog),
            ("Download savebbb", self.download_save),
            ("Load Demo Profile", self.load_demo),
            ("Max Profile", self.max_profile),
            ("Reset Default", self.reset_default),
        ]:
            tk.Button(
                btns,
                text=text,
                command=cmd,
                bg="#334155",
                fg="#f8fafc",
                relief="flat",
                padx=9,
                pady=4,
            ).pack(side="left", padx=2)

        cards = tk.Frame(self, bg="#0f172a", padx=12, pady=8)
        cards.pack(fill="x")

        lsm = tk.LabelFrame(
            cards, text="LocalSaveManager State", bg="#111827", fg="#fbbf24", padx=10, pady=8
        )
        lsm.pack(side="left", fill="y", padx=(0, 8))

        tk.Label(lsm, text="currentIndex", bg="#111827", fg="#94a3b8", font=("Segoe UI", 9)).grid(
            row=0, column=0, sticky="w"
        )
        tk.Spinbox(lsm, from_=0, to=99, textvariable=self.current_index_var, width=6).grid(
            row=1, column=0, sticky="w", pady=(0, 6)
        )

        tk.Checkbutton(
            lsm,
            text="lock",
            variable=self.lsm_lock_var,
            command=self.render_lsm_labels,
            bg="#111827",
            fg="#e2e8f0",
            selectcolor="#0f172a",
            activebackground="#111827",
        ).grid(row=0, column=1, sticky="w", padx=8)
        tk.Checkbutton(
            lsm,
            text="saveBlock",
            variable=self.lsm_save_block_var,
            command=self.render_lsm_labels,
            bg="#111827",
            fg="#e2e8f0",
            selectcolor="#0f172a",
            activebackground="#111827",
        ).grid(row=1, column=1, sticky="w", padx=8)
        tk.Checkbutton(
            lsm,
            text="var_148",
            variable=self.lsm_var148_var,
            command=self.render_lsm_labels,
            bg="#111827",
            fg="#e2e8f0",
            selectcolor="#0f172a",
            activebackground="#111827",
        ).grid(row=2, column=1, sticky="w", padx=8)

        tk.Label(
            lsm,
            textvariable=self.xp_lock_status_var,
            bg="#111827",
            fg="#34d399",
            font=("Consolas", 9, "bold"),
        ).grid(row=2, column=0, sticky="w")
        tk.Button(
            lsm,
            text="Toggle xpLocked",
            command=self.toggle_xp_lock,
            bg="#1e293b",
            fg="#fbbf24",
            relief="flat",
            padx=6,
            pady=2,
        ).grid(row=3, column=0, columnspan=2, sticky="w", pady=(6, 0))

        insp = tk.LabelFrame(
            cards,
            text="Save File & Binary / Cipher Inspector",
            bg="#111827",
            fg="#38bdf8",
            padx=10,
            pady=8,
        )
        insp.pack(side="left", fill="both", expand=True)

        insp_top = tk.Frame(insp, bg="#111827")
        insp_top.pack(fill="x")
        tk.Label(
            insp_top, textvariable=self.file_meta_var, bg="#111827", fg="#cbd5e1", font=("Segoe UI", 9)
        ).pack(side="left")
        tk.Button(
            insp_top,
            text="Fallback Profile",
            command=self.load_demo,
            bg="#1e293b",
            fg="#fde68a",
            relief="flat",
            padx=8,
            pady=2,
        ).pack(side="right", padx=2)
        tk.Button(
            insp_top,
            text="Hex / Byte View",
            command=self.toggle_hex,
            bg="#1e293b",
            fg="#7dd3fc",
            relief="flat",
            padx=8,
            pady=2,
        ).pack(side="right", padx=2)

        pack_opts = tk.Frame(insp, bg="#111827")
        pack_opts.pack(fill="x", pady=(4, 0))
        tk.Checkbutton(
            pack_opts,
            text="readUTF prefix",
            variable=self.read_utf_var,
            bg="#111827",
            fg="#e2e8f0",
            selectcolor="#0f172a",
            activebackground="#111827",
        ).pack(side="left", padx=(0, 12))
        tk.Checkbutton(
            pack_opts,
            text="Compact JSON",
            variable=self.compact_json_var,
            bg="#111827",
            fg="#e2e8f0",
            selectcolor="#0f172a",
            activebackground="#111827",
        ).pack(side="left")

        self.hex_frame = tk.Frame(insp, bg="#020617", pady=4)
        hex_bar = tk.Frame(self.hex_frame, bg="#020617")
        hex_bar.pack(fill="x")
        self.hex_stats_var = tk.StringVar(value="0 bytes")
        tk.Label(
            hex_bar, textvariable=self.hex_stats_var, bg="#020617", fg="#94a3b8", font=("Consolas", 9)
        ).pack(side="left")
        tk.Button(
            hex_bar,
            text="Copy Hex",
            command=self.copy_hex,
            bg="#1e293b",
            fg="#e2e8f0",
            relief="flat",
            padx=6,
            pady=1,
        ).pack(side="right", padx=2)
        tk.Button(
            hex_bar,
            text="Download Raw Bytes",
            command=self.download_raw_bytes,
            bg="#1e293b",
            fg="#fbbf24",
            relief="flat",
            padx=6,
            pady=1,
        ).pack(side="right", padx=2)
        self.hex_dump = scrolledtext.ScrolledText(
            self.hex_frame, height=6, bg="#020617", fg="#cbd5e1", font=("Consolas", 9)
        )
        self.hex_dump.pack(fill="x")

        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True, padx=12, pady=(0, 8))

        core_tab = tk.Frame(notebook, bg="#0f172a", padx=16, pady=16)
        notebook.add(core_tab, text="Core Stats")

        tk.Label(core_tab, text="Profile Name (name):", bg="#0f172a", fg="#cbd5e1").grid(
            row=0, column=0, sticky="w", pady=6
        )
        tk.Entry(core_tab, textvariable=self.name_var, width=36).grid(
            row=0, column=1, sticky="w", padx=8
        )

        tk.Label(core_tab, text="Total XP (xp):", bg="#0f172a", fg="#cbd5e1").grid(
            row=1, column=0, sticky="w", pady=6
        )
        tk.Entry(core_tab, textvariable=self.xp_var, width=24).grid(
            row=1, column=1, sticky="w", padx=8
        )
        tk.Label(
            core_tab,
            textvariable=self.rank_var,
            bg="#0f172a",
            fg="#fbbf24",
            font=("Consolas", 11, "bold"),
        ).grid(row=1, column=2, sticky="w")

        tk.Label(core_tab, text="Monkey Money (monkeyMoney):", bg="#0f172a", fg="#cbd5e1").grid(
            row=2, column=0, sticky="w", pady=6
        )
        tk.Entry(core_tab, textvariable=self.mm_var, width=24).grid(
            row=2, column=1, sticky="w", padx=8
        )

        dec_tab = tk.Frame(notebook, bg="#0f172a", padx=12, pady=12)
        notebook.add(dec_tab, text="Decoder & AirLoader Lab")

        key_row = tk.Frame(dec_tab, bg="#0f172a")
        key_row.pack(fill="x", pady=(0, 4))
        tk.Label(key_row, text="Optional XOR Key:", bg="#0f172a", fg="#cbd5e1").pack(side="left")
        tk.Entry(key_row, textvariable=self.xor_key_var, width=22).pack(side="left", padx=6)
        tk.Button(
            key_row,
            text="Use Key: sassasdio",
            command=self.use_airloader_key,
            bg="#334155",
            fg="#fde68a",
            relief="flat",
            padx=8,
            pady=2,
        ).pack(side="left", padx=2)
        tk.Button(
            key_row,
            text="Test Sample eNo...",
            command=self.load_sample_zlib,
            bg="#334155",
            fg="#7dd3fc",
            relief="flat",
            padx=8,
            pady=2,
        ).pack(side="left", padx=2)

        self.decoder_in = scrolledtext.ScrolledText(
            dec_tab, height=7, bg="#020617", fg="#e2e8f0", insertbackground="#fff", font=("Consolas", 10)
        )
        self.decoder_in.pack(fill="x", pady=(0, 6))

        d_btns = tk.Frame(dec_tab, bg="#0f172a")
        d_btns.pack(fill="x", pady=(0, 6))
        tk.Button(
            d_btns,
            text="Auto-Decode & Decompress",
            command=self.run_auto_decode,
            bg="#f59e0b",
            fg="#0f172a",
            relief="flat",
            padx=10,
            pady=4,
        ).pack(side="left", padx=2)
        tk.Button(
            d_btns,
            text="Pack AirLoader Save (Hex)",
            command=self.pack_airloader_hex,
            bg="#334155",
            fg="#fde68a",
            relief="flat",
            padx=10,
            pady=4,
        ).pack(side="left", padx=2)
        tk.Button(
            d_btns,
            text="Download savebbb File",
            command=self.download_save,
            bg="#f97316",
            fg="#0f172a",
            relief="flat",
            padx=10,
            pady=4,
        ).pack(side="left", padx=2)
        tk.Button(
            d_btns,
            text="Re-Encode -> eNo... Base64",
            command=self.encode_to_savebbb_b64,
            bg="#0284c7",
            fg="#f8fafc",
            relief="flat",
            padx=10,
            pady=4,
        ).pack(side="left", padx=2)
        tk.Button(
            d_btns,
            text="Apply Decoded JSON",
            command=self.apply_decoder_output,
            bg="#10b981",
            fg="#0f172a",
            relief="flat",
            padx=10,
            pady=4,
        ).pack(side="left", padx=2)

        self.decoder_log_var = tk.StringVar(value="Pipeline status: waiting for input.")
        tk.Label(
            dec_tab,
            textvariable=self.decoder_log_var,
            bg="#020617",
            fg="#cbd5e1",
            anchor="w",
            padx=8,
            pady=4,
            font=("Consolas", 9),
        ).pack(fill="x", pady=(0, 4))

        self.decoder_out = scrolledtext.ScrolledText(
            dec_tab, height=11, bg="#020617", fg="#6ee7b7", insertbackground="#fff", font=("Consolas", 10)
        )
        self.decoder_out.pack(fill="both", expand=True)

        raw_tab = tk.Frame(notebook, bg="#0f172a", padx=12, pady=12)
        notebook.add(raw_tab, text="Raw JSON & Export")

        r_btns = tk.Frame(raw_tab, bg="#0f172a")
        r_btns.pack(fill="x", pady=(0, 6))
        tk.Button(
            r_btns,
            text="Apply JSON",
            command=self.apply_raw_json,
            bg="#f59e0b",
            fg="#0f172a",
            relief="flat",
            padx=10,
            pady=4,
        ).pack(side="left", padx=2)
        tk.Button(
            r_btns,
            text="Download savebbb",
            command=self.download_save,
            bg="#f97316",
            fg="#0f172a",
            relief="flat",
            padx=10,
            pady=4,
        ).pack(side="left", padx=2)
        tk.Button(
            r_btns,
            text="Unblock Script (.ps1)",
            command=self.download_unblock_ps1,
            bg="#334155",
            fg="#fde68a",
            relief="flat",
            padx=10,
            pady=4,
        ).pack(side="left", padx=2)
        tk.Button(
            r_btns,
            text="Download JSON",
            command=self.export_json,
            bg="#10b981",
            fg="#0f172a",
            relief="flat",
            padx=10,
            pady=4,
        ).pack(side="left", padx=2)

        self.raw_json_text = scrolledtext.ScrolledText(
            raw_tab, bg="#020617", fg="#e2e8f0", insertbackground="#fff", font=("Consolas", 10)
        )
        self.raw_json_text.pack(fill="both", expand=True)

        status = tk.Label(
            self,
            textvariable=self.status_var,
            bg="#1e293b",
            fg="#93c5fd",
            anchor="w",
            padx=12,
            pady=6,
            font=("Consolas", 9),
        )
        status.pack(fill="x", side="bottom")

    def render_lsm_labels(self):
        self.xp_lock_status_var.set(f"XP Lock: {'Active' if self.xp_locked else 'Unlocked'}")

    def toggle_xp_lock(self):
        self.xp_locked = not self.xp_locked
        self.render_lsm_labels()

    def toggle_hex(self):
        self.hex_visible = not self.hex_visible
        if self.hex_visible:
            self.hex_frame.pack(fill="x", pady=(6, 0))
        else:
            self.hex_frame.pack_forget()

    def copy_hex(self):
        data = self.raw_bytes or json.dumps(self.profile).encode("utf-8")
        self.clipboard_clear()
        self.clipboard_append(data.hex(" ").upper())
        self.status_var.set("Copied hex dump to clipboard.")

    def download_raw_bytes(self):
        data = self.raw_bytes or json.dumps(self.profile).encode("utf-8")
        path = filedialog.asksaveasfilename(title="Download Raw Bytes", initialfile="raw_save.bin")
        if path:
            with open(path, "wb") as f:
                f.write(data)
            self.status_var.set(f"Saved raw bytes to {os.path.basename(path)}.")

    def sync_from_vars(self):
        self.profile["name"] = self.name_var.get()
        try:
            self.profile["xp"] = max(0, int(float(self.xp_var.get() or 0)))
        except ValueError:
            self.profile["xp"] = 0
        try:
            self.profile["monkeyMoney"] = int(float(self.mm_var.get() or 0))
        except ValueError:
            self.profile["monkeyMoney"] = 0

    def render_all(self):
        self.name_var.set(str(self.profile.get("name", "")))
        xp = int(self.profile.get("xp", 0) or 0)
        self.xp_var.set(str(xp))
        self.mm_var.set(str(self.profile.get("monkeyMoney", 0) or 0))
        self.rank_var.set(f"Rank {compute_rank(xp)}")
        self.render_lsm_labels()
        self.raw_json_text.delete("1.0", "end")
        self.raw_json_text.insert("1.0", json.dumps(self.profile, indent=2))
        data = self.raw_bytes or json.dumps(self.profile).encode("utf-8")
        self.hex_stats_var.set(f"{len(data):,} bytes")
        self.hex_dump.delete("1.0", "end")
        self.hex_dump.insert("1.0", format_hex_dump(data, 1024))

    def open_paste_dialog(self):
        win = tk.Toplevel(self)
        win.title("Paste JSON, Hex, eNo..., or Save Bytes")
        win.geometry("640x320")
        win.configure(bg="#0f172a")
        txt = scrolledtext.ScrolledText(win, bg="#020617", fg="#e2e8f0", font=("Consolas", 10))
        txt.pack(fill="both", expand=True, padx=10, pady=10)

        def submit():
            raw = txt.get("1.0", "end").strip()
            win.destroy()
            if not raw:
                return
            data = hex_to_bytes(raw) or raw.encode("utf-8")
            res = attempt_auto_decode(data, self.xor_key_var.get())
            decoded_ok = bool(res["ok"] and isinstance(res["json"], dict))
            if decoded_ok:
                self.profile = sanitize_profile(res["json"])
                self._record_uploaded_baseline(data, True, res.get("steps", []))
                self.file_meta_var.set(
                    f"Pasted payload ({len(data):,} bytes, SHA-256 {self.original_sha256[:12]}...) — {res['format']}"
                )
                self.render_all()
                self.status_var.set(f"Decoded pasted input ({res['format']}).")
            else:
                self._record_uploaded_baseline(data, False, res.get("steps", []))
                self.decoder_in.delete("1.0", "end")
                self.decoder_in.insert("1.0", raw)
                self.decoder_log_var.set(f"Pipeline: {' -> '.join(res['steps'])}")
                self.status_var.set("Loaded pasted input into Decoder Lab.")

        tk.Button(
            win,
            text="Import & Auto-Decode",
            command=submit,
            bg="#f59e0b",
            fg="#0f172a",
            relief="flat",
            padx=12,
            pady=6,
        ).pack(pady=(0, 10))

    def upload_save(self):
        path = filedialog.askopenfilename(title="Select BTD5 Save File")
        if not path:
            return
        with open(path, "rb") as f:
            data = f.read()
        res = attempt_auto_decode(data, self.xor_key_var.get())
        decoded_ok = bool(res["ok"] and isinstance(res["json"], dict))
        if decoded_ok:
            self.profile = sanitize_profile(res["json"])
            self._record_uploaded_baseline(data, True, res.get("steps", []))
            self.file_meta_var.set(
                f"Loaded \"{os.path.basename(path)}\" ({len(data):,}B, SHA-256 {self.original_sha256[:12]}...) — {res['format']}"
            )
            self.render_all()
            self.status_var.set(
                f"Decoded {os.path.basename(path)} ({res['format']}): {' -> '.join(res['steps'])}"
            )
        else:
            self._record_uploaded_baseline(data, False, res.get("steps", []))
            self.decoder_in.delete("1.0", "end")
            self.decoder_in.insert("1.0", data.hex(" ").upper())
            self.decoder_log_var.set(f"Pipeline: {' -> '.join(res['steps'])}")
            self.file_meta_var.set(
                f"Loaded \"{os.path.basename(path)}\" ({len(data):,}B, SHA-256 {self.original_sha256[:12]}...) — {res['format']}"
            )
            self.render_all()
            self.status_var.set(f"Loaded raw hex into Decoder Lab: {' -> '.join(res['steps'])}")

    def download_save(self):
        self.sync_from_vars()
        idx = max(0, int(self.current_index_var.get() or 0))
        default_name = f"{AIRLOADER_SAVE_PREFIX}-{idx + 1}"
        out_path = filedialog.asksaveasfilename(
            title="Save Encrypted BTD5 Profile", initialfile=default_name
        )
        if not out_path:
            return

        current_snapshot = json.dumps(sanitize_profile(dict(self.profile)), sort_keys=True)
        is_unchanged = (
            self.original_raw_bytes is not None
            and self.original_profile_snapshot == current_snapshot
        )

        if is_unchanged:
            out_bytes = self.original_raw_bytes
            out_hash = compute_sha256(out_bytes)
            with open(out_path, "wb") as f:
                f.write(out_bytes)
            msg = (
                f"Saved unchanged original bytes to \"{os.path.basename(out_path)}\" "
                f"({len(out_bytes)}B, SHA-256 exact match: {out_hash[:16]}...)."
            )
            self.decoder_log_var.set(msg)
            self.status_var.set(msg)
            messagebox.showinfo(
                "Saved (Hash Preserved)",
                f"Wrote {out_path} ({len(out_bytes)} bytes, SHA-256 matches original).",
            )
            return

        self.profile = ensure_object_helper_schema(self.profile)
        enc, framed, deflated_len, key_used = pack_airloader_save(
            self.profile,
            self.xor_key_var.get() or AIRLOADER_XOR_KEY,
            use_read_utf=bool(self.read_utf_var.get()),
            compact_json=bool(self.compact_json_var.get()),
        )
        out_hash = compute_sha256(enc)
        with open(out_path, "wb") as f:
            f.write(enc)

        hash_note = ""
        if self.original_sha256 and out_hash != self.original_sha256:
            hash_note = (
                f" WARNING: Profile modified, so SHA-256 changed "
                f"({self.original_sha256[:12]}... -> {out_hash[:12]}...)."
            )

        msg = (
            f"Downloaded \"{os.path.basename(out_path)}\" [idx={idx}] ({len(enc)}B XOR \"{key_used}\" "
            f"over {deflated_len}B deflate-raw{', readUTF framed' if framed else ''}).{hash_note}"
        )
        self.decoder_log_var.set(msg)
        self.status_var.set(msg)
        if hash_note:
            messagebox.showwarning("Saved (Hash Changed)", msg)
        else:
            messagebox.showinfo("Saved", f"Wrote {out_path} ({len(enc)} bytes).")

    def download_unblock_ps1(self):
        idx = max(0, int(self.current_index_var.get() or 0))
        filename = f"{AIRLOADER_SAVE_PREFIX}-{idx + 1}"
        out_path = filedialog.asksaveasfilename(
            title="Save Unblock Script",
            initialfile=f"unblock_{filename}.ps1",
            defaultextension=".ps1",
        )
        if not out_path:
            return
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(build_unblock_ps1(filename))
        self.status_var.set(f"Saved {os.path.basename(out_path)}.")

    def use_airloader_key(self):
        self.xor_key_var.set(AIRLOADER_XOR_KEY)
        self.decoder_log_var.set(
            f"Set XOR key to AirLoader default \"{AIRLOADER_XOR_KEY}\" "
            f"(save prefix: \"{AIRLOADER_SAVE_PREFIX}\", _SafeCls_0(-547,-828): \"{AIRLOADER_KEVE_STR}\")."
        )

    def load_sample_zlib(self):
        sample_json = json.dumps(create_demo_profile()).encode("utf-8")
        b64 = base64.b64encode(zlib_compress(sample_json)).decode("ascii")
        self.decoder_in.delete("1.0", "end")
        self.decoder_in.insert("1.0", b64)
        self.decoder_log_var.set("Loaded sample zlib-compressed Base64 profile.")

    def load_demo(self):
        self.profile = create_demo_profile()
        self.original_raw_bytes = None
        self.original_sha256 = None
        self.original_profile_snapshot = None
        self.upload_had_read_utf = True
        self.read_utf_var.set(True)
        self.render_all()
        self.status_var.set("Loaded demo profile.")

    def max_profile(self):
        self.sync_from_vars()
        self.profile = apply_max_profile_as3(self.profile)
        self.render_all()
        self.status_var.set(
            "Maxed XP, Monkey Money, unlocked AS3 towers & tower XP, granted ConsumableFactory agents, and populated track medals."
        )

    def reset_default(self):
        self.profile = {
            "objectType": "profile::Profile",
            "name": "MonkeyCommander",
            "xp": 0,
            "monkeyMoney": 0,
            "version": 1,
        }
        self.original_raw_bytes = None
        self.original_sha256 = None
        self.original_profile_snapshot = None
        self.upload_had_read_utf = True
        self.read_utf_var.set(True)
        self.render_all()
        self.status_var.set("Reset to default.")

    def run_auto_decode(self):
        raw = self.decoder_in.get("1.0", "end").strip()
        if not raw:
            return
        data = hex_to_bytes(raw) or raw.encode("utf-8")
        res = attempt_auto_decode(data, self.xor_key_var.get())
        self.decoder_out.delete("1.0", "end")
        self.decoder_out.insert("1.0", res["text"])
        self.decoder_log_var.set(
            f"Status: {'SUCCESS' if res['ok'] else 'FAILED'} | Format: {res['format']} | "
            f"Steps: {' -> '.join(res['steps'])}"
        )

    def pack_airloader_hex(self):
        self.sync_from_vars()
        self.profile = ensure_object_helper_schema(self.profile)
        enc, framed, deflated_len, key_used = pack_airloader_save(
            self.profile,
            self.xor_key_var.get() or AIRLOADER_XOR_KEY,
            use_read_utf=bool(self.read_utf_var.get()),
            compact_json=bool(self.compact_json_var.get()),
        )
        self.decoder_out.delete("1.0", "end")
        self.decoder_out.insert("1.0", enc.hex(" ").upper())
        self.decoder_log_var.set(
            f"Packed AirLoader save ({'framed' if framed else 'raw'} -> {deflated_len}B deflate-raw -> "
            f"XOR \"{key_used}\" -> {len(enc)}B)."
        )

    def encode_to_savebbb_b64(self):
        self.sync_from_vars()
        compressed = zlib_compress(json.dumps(self.profile).encode("utf-8"))
        b64 = base64.b64encode(compressed).decode("ascii")
        self.decoder_out.delete("1.0", "end")
        self.decoder_out.insert("1.0", b64)
        self.decoder_log_var.set(f"Encoded active profile to zlib+Base64 ({len(b64)} chars).")

    def apply_decoder_output(self):
        try:
            parsed = json.loads(self.decoder_out.get("1.0", "end").strip())
            if not isinstance(parsed, dict):
                raise ValueError("JSON root must be an object.")
            self.profile = sanitize_profile(parsed)
            self.render_all()
            self.status_var.set("Applied decoded JSON to profile.")
        except Exception as exc:
            messagebox.showerror("Invalid JSON", str(exc))

    def apply_raw_json(self):
        try:
            parsed = json.loads(self.raw_json_text.get("1.0", "end"))
            if not isinstance(parsed, dict):
                raise ValueError("JSON root must be an object.")
            self.profile = sanitize_profile(parsed)
            self.render_all()
            self.status_var.set("Applied raw JSON.")
        except Exception as exc:
            messagebox.showerror("JSON Error", str(exc))

    def export_json(self):
        self.sync_from_vars()
        out_path = filedialog.asksaveasfilename(
            title="Export JSON", initialfile="btd5_profile.json", defaultextension=".json"
        )
        if not out_path:
            return
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(self.profile, f, indent=2)
        self.status_var.set(f"Exported {os.path.basename(out_path)}.")


if __name__ == "__main__":
    BTD5EditorApp().mainloop()
