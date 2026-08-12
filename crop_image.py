import cv2
import numpy as np
import os
import tensorflow as tf
class crop_image:

    def __init__(self):
        self.file_path = ["lip", "blush"]
        self.cropped_circular_img = None


    def crop_image_to_circle(self):
        for path in self.file_path:
            if not os.path.exists(path):
                continue
            for file_name in os.listdir(path):
                file_path = os.path.join(path, file_name)
                if os.path.isfile(file_path):
                    self._crop_and_save_image(file_path)
    # Load the image
    def _crop_and_save_image(self, file_path):
        img = cv2.imread(file_path)
        if img is None:
            return
        else:
            # Define the cropping coordinates (e.g., crop a 100x100 pixel region starting at (50, 50))
            h, w, _ = img.shape
            center_x, center_y = w//2, h//2
            radius = min(center_x, center_y) - 10  # Use half the smaller dimension for a circular crop
            # Perform the crop
            mask = np.zeros((h,w),dtype=np.uint8)
            cv2.circle(mask, (center_x, center_y), radius, (255, 255, 255), -1)
            # Apply the mask to the image
            result = cv2.bitwise_and(img, img, mask=mask)
            x, y, w_crop, h_crop = cv2.boundingRect(mask)
            self.cropped_circular_img = result[y:y+h_crop, x:x+w_crop]
            self._save_cropped_image(file_path, self.cropped_circular_img)

    def _save_cropped_image(self, file_path, cropped_circular_img):
            # Display the original and cropped images (optional)
            cv2.waitKey(1)
            cv2.destroyAllWindows()
            cv2.imwrite(file_path, self.cropped_circular_img)