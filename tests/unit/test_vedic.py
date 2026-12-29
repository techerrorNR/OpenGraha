from opengraha.vedic import classify

def test_boundaries():
    assert classify(0)["rashi"] == "Mesha"
    assert classify(30)["rashi"] == "Vrishabha"
    assert classify(360 - 1e-9)["nakshatra"] == "Revati"
    assert classify(360 / 27 / 4 - 1e-9)["pada"] == 1
    assert classify(360 / 27 / 4)["pada"] == 2

