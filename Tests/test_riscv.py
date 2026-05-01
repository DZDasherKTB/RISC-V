import pytest
import os
import tempfile
import json
from extract_RISCV_JSON import get_json_extensions

# Test Tier 1 Parsing Logic 

def test_json_extension_extraction():
    #(simulating instr_dict.json)
    mock_data = {
        "add": {"extension": ["rv_i"]},
        "sh1add": {"extension": ["rv32_zba", "rv64_zba"]},
        "fake_instr": {"extension": "rv_fake"}
    }
    
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix=".json") as tmp:
        json.dump(mock_data, tmp)
        tmp_path = tmp.name

    try:
        exts = get_json_extensions(tmp_path)
        
        # Assertions: Did it strip 'rv_' and group them correctly?
        assert "i" in exts
        assert "zba" in exts
        assert "fake" in exts
        assert "rv32_zba" not in exts 
    finally:
        os.remove(tmp_path)