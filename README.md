Save files are located in C:\Users\ *user*\AppData\Roaming\com.ninjakiwi.BloonsTD5Deluxe\Local Store
<img width="1360" height="768" alt="Screenshot 2026-12-18 115705" src="https://github.com/user-attachments/assets/d192c79b-6a87-4d8a-ba05-7de76e717e00" />

<img width="1360" height="768" alt="image" src="https://github.com/user-attachments/assets/74e13be3-345b-4f4f-b116-d577378531c2" />
# BTD5 Deluxe Profile Editor (`DeluxeSafecracker.py`)

A Python Tkinter GUI utility for inspecting, decoding, editing, maxing, and repacking **Bloons TD 5 Deluxe** save profiles (`save-1`, `savebbb`, raw/XOR-deflated AirLoader payloads, and JSON)[cite: 1].

## Features

- **Core Profile Editing**: Update profile `name`, total `xp` (with automatic rank calculation via `XP_GATES`), and `monkeyMoney`[cite: 1].
- **LocalSaveManager State Controls**: Toggle `lock`, `saveBlock`, `var_148`, `xpLocked`, and `currentIndex` (`save-<n>` naming)[cite: 1].
- **Save File & Cipher Inspector**:
  - Upload save files or paste JSON, hex, or Base64 (`eNo...`) payloads[cite: 1].
  - Auto-decode / decompress (`zlib` deflate, `gzip`, raw deflate, Base64, hex, and AirLoader XOR with key `sassasdio`)[cite: 1].
  - Optional `readUTF` framing, compact JSON toggle, hex dump viewer, copy-hex, and raw byte export[cite: 1].
  - Preserves original bytes/SHA-256 when saving an unchanged imported profile[cite: 1].
- **AS3 Schema & Max Profile (`apply_max_profile_as3`)**:
  - Sanitizes unknown keys and normalizes AS3 `Vector.<...>` / `objectType` structures for `ObjectHelper.deserializeObject`[cite: 1].
  - Maxes XP, Monkey Money, tower XP (`DELUXE_TOWERS`), agent counts/usage (`DELUXE_AGENTS`), premiums (`DELUXE_PREMIUMS`), specialties, and `trackMedals` (`profile::TrackMedalDef`)[cite: 1].
  - Generates track medals across `DELUXE_TRACKS` for modes `0`, `1`, and `2` with both `reverse: false` and `reverse: true` (deduplicating existing entries)[cite: 1].
- **Export & Helpers**: Export JSON, pack AirLoader hex, re-encode to zlib+Base64, and generate a Windows `.ps1` unblock script for downloaded save files[cite: 1].

## Requirements

- Python 3.x (standard library only: `tkinter`, `zlib`, `gzip`, `hashlib`, `json`, `base64`, `binascii`, `re`, `os`)[cite: 1].

## Usage

```bash
python DeluxeSafecracker.py
