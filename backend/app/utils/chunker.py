import ast
from typing import List, Dict, Any


def recursive_character_split(
    text: str, chunk_size: int = 1000, chunk_overlap: int = 200
) -> List[str]:
    """Split text into chunks using a list of separators recursively."""
    separators = ["\n\n", "\n", " ", ""]
    
    def split_text(txt: str, current_seps: List[str]) -> List[str]:
        if len(txt) <= chunk_size:
            return [txt]
        
        if not current_seps:
            return [txt[i : i + chunk_size] for i in range(0, len(txt), chunk_size - chunk_overlap)]
        
        sep = current_seps[0]
        splits = txt.split(sep)
        chunks = []
        current_chunk = ""
        
        for part in splits:
            part_str = part + (sep if sep != "" else "")
            
            if len(part_str) > chunk_size:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                    current_chunk = ""
                chunks.extend(split_text(part_str, current_seps[1:]))
            elif len(current_chunk) + len(part_str) > chunk_size:
                chunks.append(current_chunk.strip())
                overlap_start = max(0, len(current_chunk) - chunk_overlap)
                current_chunk = current_chunk[overlap_start:] + part_str
            else:
                current_chunk += part_str
                
        if current_chunk:
            chunks.append(current_chunk.strip())
            
        return chunks

    return split_text(text, separators)


def python_ast_split(code: str) -> List[Dict[str, Any]]:
    """Parse Python code using AST and extract structural code chunks."""
    chunks = []
    
    try:
        root = ast.parse(code)
    except SyntaxError as e:
        return [{"content": code, "metadata": {"type": "file_fallback", "error": str(e)}}]

    lines = code.splitlines()

    def get_node_source(node: ast.AST) -> str:
        start_line = node.lineno - 1
        end_line = getattr(node, "end_lineno", len(lines))
        return "\n".join(lines[start_line:end_line])

    module_doc = ast.get_docstring(root)
    if module_doc:
        chunks.append({
            "content": f'"""\n{module_doc}\n"""',
            "metadata": {
                "type": "module_doc",
                "name": "module"
            }
        })

    for node in root.body:
        if isinstance(node, ast.ClassDef):
            class_doc = ast.get_docstring(node)
            class_methods = []
            
            for child in node.body:
                if isinstance(child, ast.FunctionDef):
                    method_source = get_node_source(child)
                    method_doc = ast.get_docstring(child)
                    chunks.append({
                        "content": method_source,
                        "metadata": {
                            "type": "class_method",
                            "name": child.name,
                            "class_parent": node.name,
                            "docstring": method_doc or ""
                        }
                    })
                    class_methods.append(child.name)
            
            class_source = get_node_source(node)
            chunks.append({
                "content": class_source,
                "metadata": {
                    "type": "class_definition",
                    "name": node.name,
                    "methods": class_methods,
                    "docstring": class_doc or ""
                }
            })
            
        elif isinstance(node, ast.FunctionDef):
            func_source = get_node_source(node)
            func_doc = ast.get_docstring(node)
            chunks.append({
                "content": func_source,
                "metadata": {
                    "type": "function",
                    "name": node.name,
                    "docstring": func_doc or ""
                }
            })
            
    if not chunks:
        chunks.append({
            "content": code,
            "metadata": {
                "type": "file"
            }
        })
        
    return chunks
