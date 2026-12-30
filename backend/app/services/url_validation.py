from urllib.parse import urlsplit 


class InvalidTargetUrl(ValueError):
    pass

def validate_target_url(url:str ,base_url:str):
    u = urlsplit(url)
    b = urlsplit(base_url)

    if u.hostname == b.hostname:
        raise InvalidTargetUrl("Same url as base url")
    elif u.scheme not in ("https","https"):
        raise InvalidTargetUrl("Invalid Schema")
    elif u.hostname==None:
        raise InvalidTargetUrl("Empty hosta")
    elif len(url)>2048:
        raise InvalidTargetUrl("Too many characters")