from typing import Union


def parse_content_type(content_type: str) -> tuple[str, dict[str, str]]:
    s = content_type.split(";")
    media_type = s[0]
    directives = {}
    for directive in s[1:]:
        sp = directive.split("=")
        if len(sp) == 2:
            directives[sp[0].strip()] = sp[1].strip()
    return media_type, directives


def generate_preview(
    raw_data: bytes, content_type: str, content_encoding: str
) -> dict[str, Union[str, bool]]:
    body: dict[str, Union[str, bool]] = {}

    body["content_type"] = content_type

    if "image/" in content_type.lower():
        body["image"] = True
    else:
        pass

    return body
