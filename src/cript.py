from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

IT_PBKDF2 = 200_000
LEN_CHEIE = 32


def _b64e(dat: bytes) -> str:
    return base64.urlsafe_b64encode(dat).decode("ascii")


def _b64d(txt: str) -> bytes:
    return base64.urlsafe_b64decode(txt.encode("ascii"))


def _deriva_cheie(par: str, sare: bytes, it: int = IT_PBKDF2) -> bytes:
    return hashlib.pbkdf2_hmac("sha256", par.encode("utf-8"), sare, it, dklen=LEN_CHEIE)


def gen_verf(par: str) -> tuple[str, str]:
    sare = os.urandom(16)
    dig = _deriva_cheie(par, sare)
    return sare.hex(), dig.hex()


def verif_par(par: str, sare_hex: str, dig_hex: str) -> bool:
    sare = bytes.fromhex(sare_hex)
    exp = bytes.fromhex(dig_hex)
    act = _deriva_cheie(par, sare)
    return hmac.compare_digest(act, exp)


def cripteaza_text(txt: str, par: str) -> str:
    sare = os.urandom(16)
    iv = os.urandom(12)
    cheie = _deriva_cheie(par, sare)
    aes = AESGCM(cheie)
    cif = aes.encrypt(iv, txt.encode("utf-8"), None)
    env = {
        "it": IT_PBKDF2,
        "s": _b64e(sare),
        "iv": _b64e(iv),
        "c": _b64e(cif),
    }
    return _b64e(json.dumps(env, separators=(",", ":")).encode("utf-8"))


def decripteaza_text(env_txt: str, par: str) -> str:
    try:
        env_raw = _b64d(env_txt)
        env = json.loads(env_raw.decode("utf-8"))
        sare = _b64d(env["s"])
        iv = _b64d(env["iv"])
        cif = _b64d(env["c"])
        it = int(env.get("it", IT_PBKDF2))
        cheie = _deriva_cheie(par, sare, it=it)
        aes = AESGCM(cheie)
        dec = aes.decrypt(iv, cif, None)
        return dec.decode("utf-8")
    except Exception as exc:
        raise ValueError("Decriptare esuata. Parola sau date invalide.") from exc

