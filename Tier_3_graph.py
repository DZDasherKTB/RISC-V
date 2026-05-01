import json
import itertools
from pyvis.network import Network

def generate_interactive_graph(json_path: str, output_html: str = "shared_extensions_graph.html"):
    """Reads JSON and generates an interactive HTML network graph using PyVis."""
    print(f"[*] Reading '{json_path}' to build interactive shared instruction graph...")
    
    try:
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except Exception as e:
        print(f"Error reading JSON: {e}")
        return
    
    shared_pairs = {}

    for mnemonic, details in data.items():
        if not isinstance(details, dict):
            continue
            
        exts = details.get("extension", [])
        if isinstance(exts, str):
            exts = [exts]

        clean_exts = []
        for ext in exts:
            clean = str(ext).lower().replace('rv32_', '').replace('rv64_', '').replace('rv_', '')
            clean_exts.append(clean)

        if len(clean_exts) > 1:
            for ext_a, ext_b in itertools.combinations(sorted(clean_exts), 2):
                pair = (ext_a, ext_b)
                if pair not in shared_pairs:
                    shared_pairs[pair] = []
                shared_pairs[pair].append(mnemonic.upper())

    if not shared_pairs:
        print("No shared instructions found to graph.")
        return
    
    net = Network(height="750px", width="100%", bgcolor="#222222", font_color="white", select_menu=True)
    
    for (ext_a, ext_b), instructions in shared_pairs.items():
        net.add_node(ext_a, label=ext_a, title=f"Extension: {ext_a}", color="#00ffcc")
        net.add_node(ext_b, label=ext_b, title=f"Extension: {ext_b}", color="#00ffcc")
        
        hover_text = f"Shared: {', '.join(instructions)}"
        net.add_edge(ext_a, ext_b, title=hover_text, width=len(instructions))

    net.toggle_physics(True)

    net.write_html(output_html)
    print(f"Interactive graph saved as '{output_html}'.")

if __name__ == "__main__":
    generate_interactive_graph("instr_dict.json")