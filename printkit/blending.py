from pypdf.generic import (
    BooleanObject, DictionaryObject, FloatObject, NameObject,
)

from .styles import BLEND_MODES


def blend_layers(layers):
    """Reserve a distinct WeasyPrint group opacity for each blend layer.

    The renderer uses opacity to isolate the contents of a layer into a PDF
    Form XObject. The final PDF replaces that marker with the real opacity
    and blend mode before any preview or export uses the group.
    """
    reserved = {layer.get("opacity", 1) for layer in layers}
    candidate = 987654321
    result = {}
    for layer in layers:
        mode = layer.get("blend_mode", "normal")
        if mode == "normal":
            continue
        while candidate / 1_000_000_000 in reserved:
            candidate += 1
        marker = candidate / 1_000_000_000
        name = layer["id"]
        result[name] = (marker, layer.get("opacity", 1), mode)
        candidate += 1
    return result


def apply_blends(page, blends, press):
    resources = page["/Resources"]
    states = resources.get("/ExtGState")
    groups = resources.get("/XObject")
    content = page.get_contents()
    if states is None or groups is None or content is None:
        raise ValueError("The renderer did not produce transparency groups for blend layers.")
    states, groups = states.get_object(), groups.get_object()
    operations = content.operations
    for name, (marker, opacity, mode) in blends.items():
        key = f"/a{marker}"
        matches = [
            index for index, (args, operator) in enumerate(operations[:-1])
            if operator == b"gs" and args == [key] and operations[index + 1][1] == b"Do"
            and operations[index + 1][0][0] in groups
            and groups[operations[index + 1][0][0]].get("/Group", {}).get("/S") == "/Transparency"
        ]
        if len(matches) != 1 or key not in states:
            raise ValueError(f"{name}: expected one isolated PDF group for the blend layer.")
        index = matches[0]
        state_key = NameObject(f"/PrintKitBlend{len(states)}")
        states[state_key] = DictionaryObject({
            NameObject("/Type"): NameObject("/ExtGState"),
            NameObject("/BM"): NameObject(f"/{BLEND_MODES[mode]}"),
            NameObject("/ca"): FloatObject(opacity),
            NameObject("/CA"): FloatObject(opacity),
        })
        operations[index] = ([state_key], b"gs")
    content.operations = operations
    page.replace_contents(content)
    page[NameObject("/Group")] = DictionaryObject({
        NameObject("/Type"): NameObject("/Group"),
        NameObject("/S"): NameObject("/Transparency"),
        NameObject("/CS"): NameObject("/DeviceCMYK" if press else "/DeviceRGB"),
        NameObject("/I"): BooleanObject(True),
    })
