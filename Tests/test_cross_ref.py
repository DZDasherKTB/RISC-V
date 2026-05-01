
from Tier_2_cross_reference import extract_manual_extensions 
import os
import tempfile
import json

def test_context_aware_manual_extraction():
    
    with tempfile.TemporaryDirectory() as tmpdir:
        test_file_path = os.path.join(tmpdir, "test_manual.adoc")
        
        # Mock AsciiDoc text containing both real extensions and our tricky edge-cases
        mock_adoc_content = """
        == Chapter 1 ==
        Standard extensions must be implemented carefully. 
        The Zicbom extension is required for this module.
        This processor utilizes the RV64GC_Zba_Zbb architecture.
        Sign extensions are processed in the ALU.
        Finally, the M extension provides integer multiplication.
        """
        
        with open(test_file_path, 'w', encoding='utf-8') as f:
            f.write(mock_adoc_content)
            
        extracted = extract_manual_extensions(tmpdir)
        
        assert "zicbom" in extracted
        assert "zba" in extracted
        assert "zbb" in extracted
        assert "m" in extracted
        assert "i" in extracted 
        
        assert "standard" not in extracted
        assert "sign" not in extracted