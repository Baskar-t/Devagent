def test_visual_constants():
    architecture = [
        {"title": "Input", "subtitle": "VSAM / source records"},
        {"title": "Processing", "subtitle": "COBOL program"},
    ]
    flow = ["Copybook", "COBOL Program", "JCL Job"]
    impact = [{"label": "Impact Level", "value": "LOW"}]
    assert architecture[0]["title"] == "Input"
    assert flow[1] == "COBOL Program"
    assert impact[0]["label"] == "Impact Level"
