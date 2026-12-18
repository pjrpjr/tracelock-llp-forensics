from tracelock_core import screen_items

def test_homoglyph_and_ocr_and_aog():
    wl = [
        {"pn":"338-092-502-0","sn":"GWN80542","engine":"CFM56-5B"},
        {"pn":"5A2911","sn":"AB99420","engine":"V2500-A5"},
        {"pn":"UL12345","sn":"RR00812","engine":"RB211-535E4"},
    ]
    inv = [
        {"pn":"338-092-502-0","sn":"GWN8O542","engine":"CFM56-5B"},
        {"pn":"5A2911","sn":"\u0410B99420","engine":"V2500-A5"},
        {"pn":"UL12345","sn":"RR-00813","engine":"RB211-535E4"},
        {"pn":"1856M94P01","sn":"Z1","supplier":"AOG Technics"},
        {"pn":"CLEAN-1","sn":"UNIQUE999","engine":"CFM56-5B"},
    ]
    res = screen_items(inv, wl)
    classes = {h["matchClass"] for h in res["hits"]}
    assert "OCR_CONFUSION_HIT" in classes, classes
    assert "HOMOGLYPH_SPOOF" in classes, classes
    assert "NEAR_MISS_1EDIT" in classes, classes
    assert "BUILTIN_UPN_PN" in classes, classes
    assert "AOG_SUPPLIER_FLAG" in classes, classes
    assert len(res["sha256"]) == 64
    print("ALL_TESTS_PASS:", sorted(classes))

if __name__ == "__main__":
    test_homoglyph_and_ocr_and_aog()
