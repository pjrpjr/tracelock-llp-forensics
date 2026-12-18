#!/usr/bin/env python3
"""Zero-dependency TraceLock LLP & SAIB 2026-11 fuzzy homoglyph screening core (MIT)."""
from __future__ import annotations
import csv, hashlib, json, re, sys, unicodedata
from typing import Any

HOMOGLYPH_MAP = str.maketrans({
    "\u0410":"A","\u0430":"A","\u0412":"B","\u0432":"B","\u0421":"C","\u0441":"C",
    "\u0415":"E","\u0435":"E","\u041D":"H","\u043D":"H","\u0406":"I","\u0456":"I",
    "\u0408":"J","\u0458":"J","\u041A":"K","\u043A":"K","\u041C":"M","\u043C":"M",
    "\u041E":"O","\u043E":"O","\u0420":"P","\u0440":"P","\u0405":"S","\u0455":"S",
    "\u0422":"T","\u0442":"T","\u0425":"X","\u0445":"X","\u0423":"Y","\u0443":"Y",
    "\u0417":"3","\u0437":"3","\u0391":"A","\u0392":"B","\u0395":"E","\u0396":"Z",
    "\u0397":"H","\u0399":"I","\u039A":"K","\u039C":"M","\u039D":"N","\u039F":"O",
    "\u03A1":"P","\u03A4":"T","\u03A5":"Y","\u03A7":"X",
    "\u2010":"-","\u2011":"-","\u2012":"-","\u2013":"-","\u2014":"-","\u2212":"-"
})

CONFUSABLE_GROUPS = ("O0QD", "I1L", "S5", "B8", "G6", "Z2", "UV", "C0")
BUILTIN_UPN_PNS = {
    "1856M94P01": "FAA UPN 2023-AAE-EHL-20230801-713 (AOG Technics — GE CF6 bushing)",
    "14142302": "FAA UPN 2026 (Dave Shipley — unauthorized Cessna 182 seat cam 1414230-2)",
}

def fold_homoglyphs(s: str) -> tuple[str, bool]:
    n = unicodedata.normalize("NFKC", str(s or ""))
    out = n.translate(HOMOGLYPH_MAP).upper().strip()
    changed = any(ord(c) > 127 for c in n)
    return out, changed

def strip_id(s: str) -> str:
    return re.sub(r"[^A-Z0-9]", "", fold_homoglyphs(s)[0])

def ocr_skeleton(s: str) -> str:
    t = strip_id(s)
    return t.translate(str.maketrans({"O":"0","Q":"0","I":"1","L":"1","Z":"2","S":"5","G":"6","B":"8"}))

def is_confusable(a: str, b: str) -> bool:
    return any(a in g and b in g for g in CONFUSABLE_GROUPS)

def weighted_dist(a: str, b: str) -> float:
    m, n = len(a), len(b)
    if abs(m - n) > 2:
        return 9.0
    dp = [[0.0]*(n+1) for _ in range(m+1)]
    for i in range(m+1): dp[i][0] = float(i)
    for j in range(n+1): dp[0][j] = float(j)
    for i in range(1, m+1):
        for j in range(1, n+1):
            ca, cb = a[i-1], b[j-1]
            sub = 0.0 if ca == cb else (0.25 if is_confusable(ca, cb) else 1.0)
            dp[i][j] = min(dp[i-1][j]+1.0, dp[i][j-1]+1.0, dp[i-1][j-1]+sub)
            if i > 1 and j > 1 and ca == b[j-2] and a[i-2] == cb:
                dp[i][j] = min(dp[i][j], dp[i-2][j-2]+0.6)
    return dp[m][n]

def screen_items(items: list[dict[str, Any]], watchlist: list[dict[str, Any]]) -> dict[str, Any]:
    w_idx = []
    by_skel: dict[str, list[dict[str, Any]]] = {}
    for i, w in enumerate(watchlist):
        pn_c, sn_c = strip_id(w.get("pn", "")), strip_id(w.get("sn", ""))
        if len(sn_c) < 2 and len(pn_c) < 3:
            continue
        rec = {"row": w.get("row", i+1), "pnRaw": w.get("pn",""), "snRaw": w.get("sn",""),
               "pn": pn_c, "sn": sn_c, "pnSkel": ocr_skeleton(pn_c), "snSkel": ocr_skeleton(sn_c),
               "engine": w.get("engine",""), "source": w.get("source","Watchlist")}
        w_idx.append(rec)
        if len(rec["snSkel"]) >= 2:
            by_skel.setdefault(rec["snSkel"], []).append(rec)

    hits = []
    for i, it in enumerate(items):
        row = it.get("row", i+1)
        pn_t, pn_h = fold_homoglyphs(it.get("pn", ""))
        sn_t, sn_h = fold_homoglyphs(it.get("sn", ""))
        pn_c, sn_c = strip_id(pn_t), strip_id(sn_t)
        pn_sk, sn_sk = ocr_skeleton(pn_c), ocr_skeleton(sn_c)
        blob = f"{it.get('raw','')} {it.get('engine','')} {it.get('supplier','')}".upper()
        if pn_c in BUILTIN_UPN_PNS:
            hits.append({"row": row, "severity": "CRITICAL", "matchClass": "BUILTIN_UPN_PN", "pn": it.get("pn"), "sn": it.get("sn"), "source": BUILTIN_UPN_PNS[pn_c]})
        if "AOG TECHNICS" in blob or "AOGTECHNICS" in blob:
            hits.append({"row": row, "severity": "CRITICAL", "matchClass": "AOG_SUPPLIER_FLAG", "pn": it.get("pn"), "sn": it.get("sn"), "source": "OC-EASA-2023004901 / UK CAA SN-2023/004"})
        matched = set()
        for w in by_skel.get(sn_sk, []):
            matched.add(w["row"])
            pn_ok = not w["pn"] or not pn_c or pn_c == w["pn"]
            if sn_c == w["sn"] and pn_ok:
                mc = "HOMOGLYPH_SPOOF" if (sn_h or pn_h) else ("EXACT_MATCH" if str(it.get("sn","")).strip().upper() == w["snRaw"].strip().upper() else "SEPARATOR_VARIANT")
                hits.append({"row": row, "severity": "CRITICAL", "matchClass": mc, "pn": it.get("pn"), "sn": it.get("sn"), "watchSn": w["snRaw"], "source": w["source"]})
            elif pn_ok or pn_sk == w["pnSkel"] or weighted_dist(pn_c, w["pn"]) <= 1.25:
                hits.append({"row": row, "severity": "HIGH", "matchClass": "OCR_CONFUSION_HIT", "pn": it.get("pn"), "sn": it.get("sn"), "watchSn": w["snRaw"], "source": w["source"]})
        if len(w_idx) <= 2500 and len(sn_c) >= 2:
            for w in w_idx:
                if w["row"] in matched or not w["sn"] or abs(len(w["sn"]) - len(sn_c)) > 1:
                    continue
                d = weighted_dist(sn_c, w["sn"])
                if 0 < d <= 1.0 and (not w["pn"] or not pn_c or weighted_dist(pn_c, w["pn"]) <= 1.25):
                    hits.append({"row": row, "severity": "MEDIUM", "matchClass": "NEAR_MISS_1EDIT", "pn": it.get("pn"), "sn": it.get("sn"), "watchSn": w["snRaw"], "distance": round(d, 2), "source": w["source"]})

    digest = hashlib.sha256(json.dumps({"hits": hits, "n": len(items)}, sort_keys=True).encode()).hexdigest()
    return {"scannedItems": len(items), "watchlistEntries": len(w_idx), "hits": hits, "sha256": digest}

if __name__ == "__main__":
    if "--demo" in sys.argv:
        wl = [{"pn":"338-092-502-0","sn":"GWN80542","engine":"CFM56-5B"},{"pn":"5A2911","sn":"AB99420","engine":"V2500-A5"}]
        inv = [{"pn":"338-092-502-0","sn":"GWN8O542","engine":"CFM56-5B"},{"pn":"5A2911","sn":"\u0410B99420","engine":"V2500-A5"},{"pn":"1856M94P01","sn":"X1","supplier":"AOG Technics"}]
        print(json.dumps(screen_items(inv, wl), indent=2, ensure_ascii=False))
    else:
        print("Usage: python3 tracelock_core.py --demo")
