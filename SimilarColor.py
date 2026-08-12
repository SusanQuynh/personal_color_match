import math 
import color_convert


class SimilarColor:
    def is_similar_rgb(self, color1, color2, threshold=35):
    # Convert hex colors to RGB tuples
        color= color_convert.color_convert()
        r1, g1, b1 = color.hex_to_rgb(color1)
        r2, g2, b2 = color.hex_to_rgb(color2)

        # Calculate 3D distance
        distance = math.sqrt((r1 - r2)**2 + (g1 - g2)**2 + (b1 - b2)**2)
        return distance <= threshold
    
    