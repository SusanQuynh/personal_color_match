import colorsys
import math
from PIL import ImageColor

class color_convert:
    @staticmethod
    def hex_to_rgb(hex_color):
        return ImageColor.getrgb(hex_color)
    
    @staticmethod
    def hex_to_hsl(hex_code):
        hex_code = hex_code.lstrip('#')  # Remove '#' if present
        
        # Convert hex to RGB
        r = int(hex_code[0:2], 16) / 255.0
        g = int(hex_code[2:4], 16) / 255.0
        b = int(hex_code[4:6], 16) / 255.0

        # Convert RGB to HSL using colorsys
        h, l, s = colorsys.rgb_to_hls(r, g, b)
        
        # Note: colorsys.rgb_to_hls returns (hue, lightness, saturation)
        # We want (hue, saturation, lightness) for HSL standard
        return h, s, l
    
    @staticmethod
    def rgb_to_hex(r, g, b):
        """
        Converts RGB values to a hexadecimal color code.
        """
        return '#{:02x}{:02x}{:02x}'.format(r, g, b)

    @staticmethod 
    def myrgb_to_hsv(r, g, b):
        r /= 255.0
        g /= 255.0
        b /= 255.0
        h, s, v = colorsys.rgb_to_hsv(r, g, b)
        return h, s, v
    
    @staticmethod 
    def rgb_to_cielab(r, g, b):
        # Normalize RGB values to the 0-1 range
        r /= 255.0
        g /= 255.0
        b /= 255.0
        # Convert RGB to XYZ color space
        if r > 0.04045:
            r = ((r + 0.055) / 1.055) ** 2.4
        elif r <= 0.04045:
            r /= 12.92
        if g > 0.04045:
            g = ((g + 0.055) / 1.055) ** 2.4
        elif g <= 0.04045:
            g /= 12.92
        if b > 0.04045:
            b = ((b + 0.055) / 1.055) ** 2.4
        elif b <= 0.04045:
            b /= 12.92
        x = 0.4124 * r + 0.3576 * g + 0.1805 * b
        y = 0.2126 * r + 0.7152 * g + 0.0722 * b
        z = 0.0193 * r + 0.1192 * g + 0.9505 * b
        # Normalize for D65 illuminant
        x/= 0.95047
        y/= 1.00000
        z/= 1.08883
        # Convert XYZ to CIELAB
        if x > 0.008856:
            x = x ** (1/3)
        elif x <= 0.008856:
            x = (7.787 * x) + (16 / 116)
        if y > 0.008856:
            y = y ** (1/3)
        elif y <= 0.008856:
            y = (7.787 * y) + (16 / 116)
        if z > 0.008856:
            z = z ** (1/3)
        elif z <= 0.008856:
            z = (7.787 * z) + (16 / 116)

        # Calculate L*, a*, b*
        l = (116 * y) - 16
        a = 500 * (x - y)
        b = 200 * (y - z)
        return l, a, b