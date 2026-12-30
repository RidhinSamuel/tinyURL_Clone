"""Base62 encoding for short link codes."""


class Base62Encoder:
    """Convert a non-negative integer to Base62 text."""
 
    def encode(self, number: int) -> str:
        """Return the Base62 text of the stored number."""
        chars: list[str] = []
        if number < 0   :
            raise ValueError("Number should be a non negative number")
        if number == 0:
            return "0"
        while number > 0:
            remainder: int = number % 62
            if remainder < 10:
                chars.append(chr(ord("0") + remainder))
            elif remainder < 36:
                chars.append(chr(ord("A") + (remainder - 10)))
            else:
                chars.append(chr(ord("a") + (remainder - 36)))
            number = number//62
        return "".join(reversed(chars))
