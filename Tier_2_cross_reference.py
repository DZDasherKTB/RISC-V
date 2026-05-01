import os
import re
import glob
from extract_RISCV_JSON import get_json_extensions

def extract_manual_extensions(src_folder: str) -> set:
    """Scans AsciiDoc files for RISC-V extensions using Pure Programmatic Syntax Analysis (No Hardcoding)."""
    adoc_files = glob.glob(os.path.join(src_folder, '**', '*.adoc'), recursive=True)
    extensions = set()

    rv_base_re = re.compile(r'\bRV(?:32|64)([IMAFDQCBVHG]+)\b')
    rv_chain_re = re.compile(r'\bRV(?:32|64)[A-Z]*_([A-Za-z0-9_]+)\b')
    context_ext_re = re.compile(r'(.{0,2})\b([IMAFDQCBVH]|[ZSHX][a-z0-9]+)(?=[\s-]+extensions?\b)')

    for file in adoc_files:
        try:
            with open(file, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()

                # 1. Parse base strings
                for match in rv_base_re.finditer(content):
                    chars = match.group(1).lower()
                    if 'g' in chars:
                        extensions.update(['i', 'm', 'a', 'f', 'd'])
                        chars = chars.replace('g', '')
                    extensions.update(list(chars))

                # 2. Parse chained extensions
                for match in rv_chain_re.finditer(content):
                    ext_chunk = match.group(1) 
                    for ext in ext_chunk.split('_'):
                        if ext and ext[0].upper() in ['Z', 'S', 'H', 'X']:
                            extensions.add(ext.lower())

                # 3. using Syntax Heuristics
                for match in context_ext_re.finditer(content):
                    preceding = match.group(1)
                    ext = match.group(2).lower()

                    # Programmatic Filter: Ignore Sentence Starters
                    if not preceding or '\n' in preceding:
                        continue
                    
                    last_char = preceding.strip()
                    if last_char in ['.', '?', '!', '*', '-', '>']:
                        continue 
                        
                    extensions.add(ext)

        except Exception as e:
            print(f"Could not read {file}: {e}")

    return extensions

def main():
    json_path = "instr_dict.json"
    src_folder = "./src" 

    print("[*] Parsing JSON extensions via extract_RISCV_JSON...")
    json_exts = get_json_extensions(json_path)
    
    print(f"[*] Scanning AsciiDoc source files in '{src_folder}'...")
    manual_exts = extract_manual_extensions(src_folder)

    matched = json_exts.intersection(manual_exts)
    json_only = json_exts.difference(manual_exts)
    manual_only = manual_exts.difference(json_exts)

    print("\nCROSS-REFERENCE REPORT")

    print("-> Extensions present in instr_dict.json but NOT in ISA manual:")
    if json_only:
        print(", ".join(sorted(json_only)))
    else:
        print("None. All JSON extensions were found in the manual.")

    print("\n-> Extensions mentioned in ISA manual but NOT in instr_dict.json:")
    sorted_manual_only = sorted(manual_only)
    if sorted_manual_only:
        print(", ".join(sorted_manual_only[:50]) + ("..." if len(sorted_manual_only) > 50 else ""))
    else:
        print("None. All manual extensions are present in the JSON.")

    print("SUMMARY COUNT:")
    print(f"{len(matched)} matched, {len(json_only)} in JSON only, {len(manual_only)} in manual only")

if __name__ == "__main__":
    main()