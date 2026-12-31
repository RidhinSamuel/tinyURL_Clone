from urllib.parse import urlsplit


class InvalidTargetUrl(ValueError):
    pass

def validate_target_url(url:str ,base_url:str) ->str:
    try:
        u = urlsplit(url)
        b = urlsplit(base_url)
        u.port  # noqa: B018
    except ValueError:
        raise InvalidTargetUrl("Invalid Port")
    for ch in url:
            if 0 <= ord(ch) <= 31 or 127 <= ord(ch) <= 159:
                raise InvalidTargetUrl("contains control assignments")
    if u.scheme not in ("http","https"):
        raise InvalidTargetUrl("Invalid Schema")
    elif u.hostname==None:
        raise InvalidTargetUrl("Empty hostname")
    elif len(url)>2048:
        raise InvalidTargetUrl("Too many characters")
    elif u.hostname.rstrip(".") == b.hostname or u.hostname.rstrip(".").endswith(f".{b.hostname}"):
        #checking for own domain
        raise InvalidTargetUrl("Same base and url")
    elif u.username!=None or u.password!=None:
        raise InvalidTargetUrl("Contain username and password")
    return url
