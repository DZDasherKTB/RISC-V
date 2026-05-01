import json
import os
import re
from collections import defaultdict
from typing import Dict, List, Set

def parse_riscv_instructions(filepath: str) -> None:
    """
    Reads the RISC-V instruction JSON, groups them by extension, 
    prints a summary table, and identifies multi-extension instructions.
    """
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)

    extension_groups: Dict[str, List[str]] = defaultdict(list)
    multi_ext_instrs: Dict[str, List[str]] = {}

    for mnemonic, details in data.items():
        if not isinstance(details, dict):
            continue
            
        extensions = details.get("extension", [])
        
        if isinstance(extensions, str):
            extensions = [extensions]
        elif not isinstance(extensions, list):
            continue

        if len(extensions) > 1:
            multi_ext_instrs[mnemonic] = extensions

        for ext in extensions:
            ext_str = str(ext).strip()
            if ext_str:
                extension_groups[ext_str].append(mnemonic)

    print("\nRISC-V Extensions Summary")
    
    header_format = "{:<15} | {:<20} | {}"
    print(header_format.format("Extension Tag", "Instruction Count", "Example Mnemonic"))

    for ext in sorted(extension_groups.keys()):
        instrs = extension_groups[ext]
        count = len(instrs)
        example = f"e.g. {instrs[0].upper()}" if instrs else "N/A"
        count_str = f"{count} instructions"
        
        print(header_format.format(ext, count_str, example))

    print("\nInstructions in Multiple Extensions")
    if not multi_ext_instrs:
        print("No instructions belong to more than one extension.")
    else:
        for mnemonic, exts in sorted(multi_ext_instrs.items()):
            print(f"- {mnemonic.upper()}: {', '.join(exts)}")
    print("\n")

def get_json_extensions(filepath: str) -> Set[str]:
    """
    Helper function for Tier 2. Extracts and normalizes extension names 
    """
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)

    extensions = set()
    for details in data.values():
        if not isinstance(details, dict):
            continue
            
        exts = details.get("extension", [])
        if isinstance(exts, str):
            exts = [exts]
            
        for ext in exts:
            # To Solve Challenge in Tier 2: Strip the rv_, rv32_, rv64_ prefixes to match the manual text
            normalized = re.sub(r'^rv(?:32|64)?_', '', str(ext).lower().strip())
            if normalized:
                extensions.add(normalized)
                
    return extensions

if __name__ == "__main__":
    file_name = "instr_dict.json"
    if os.path.exists(file_name):
        parse_riscv_instructions(file_name)
    else:
        print(f"Error: Could not find {file_name}")