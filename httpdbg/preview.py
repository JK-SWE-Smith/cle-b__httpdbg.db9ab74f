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


def generate_preview(raw_data: bytes, content_type: str, content_encoding: str
    ) ->dict[str, Union[str, bool]]:
    """Generate a preview of the given data based on content type and encoding."""
    result: dict[str, Union[str, bool]] = {}
    
    # Parse content type to get the media type
    media_type, _ = parse_content_type(content_type)
    
    # Check if the content type indicates text
    text_types = ('text/', 'application/json', 'application/xml', 'application/javascript', 'application/vnd.api+json')
    is_text = any(media_type.startswith(t) for t in text_types)
    
    if is_text:
        result['is_binary'] = False
        # Determine encoding to use
        encoding = content_encoding if content_encoding else 'utf-8'
        
        # Try to decode using the provided encoding
        try:
            text = raw_data.decode(encoding)
            # Limit preview to first 1000 characters
            result['content'] = text[:1000]
        except (UnicodeDecodeError, LookupError):
            # Fallback to latin-1 which can decode any byte sequence
            try:
                text = raw_data.decode('latin-1')
                result['content'] = text[:1000]
            except:
                # If all decoding fails, treat as binary
                result['is_binary'] = True
                result['content'] = '[Unable to decode text content]'
    else:
        # Binary content (images, audio, video, etc.)
        result['is_binary'] = True
        result['content'] = f'[{media_type} binary content]'
    
    return result
