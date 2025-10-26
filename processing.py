import cv2
import numpy as np

def cartoonify(img):
    """
    Applies a classic cartoon effect by reducing the color palette and outlining edges.
    """
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    gray = cv2.medianBlur(gray, 5)
    edges = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 9, 9)
    color = cv2.bilateralFilter(img, 9, 250, 250)
    cartoon = cv2.bitwise_and(color, color, mask=edges)
    return cartoon

def sketch_style(img):
    """
    Creates a black and white pencil sketch effect.
    """
    gray_img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    inverted_gray_img = 255 - gray_img
    blurred_img = cv2.GaussianBlur(inverted_gray_img, (21, 21), 0)
    inverted_blurred_img = 255 - blurred_img
    pencil_sketch = cv2.divide(gray_img, inverted_blurred_img, scale=256.0)
    return cv2.cvtColor(pencil_sketch, cv2.COLOR_GRAY2BGR)

def pencil_color(img):
    """
    Creates a colored pencil sketch effect by overlaying a sketch on a smoothed image.
    """
    gray_img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    inverted_gray_img = 255 - gray_img
    blurred_img = cv2.GaussianBlur(inverted_gray_img, (21, 21), 0)
    inverted_blurred_img = 255 - blurred_img
    pencil_sketch = cv2.divide(gray_img, inverted_blurred_img, scale=256.0)
    sketch_bgr = cv2.cvtColor(pencil_sketch, cv2.COLOR_GRAY2BGR)
    color_smoothed = cv2.bilateralFilter(img, d=9, sigmaColor=250, sigmaSpace=250)
    pencil_color_img = cv2.addWeighted(color_smoothed, 0.7, sketch_bgr, 0.3, 0)
    return pencil_color_img

def watercolor_effect(img):
    """
    Applies a watercolor painting effect.
    """
    return cv2.stylization(img, sigma_s=100, sigma_r=0.45)

def pop_art(img):
    """
    Applies a vibrant, high-contrast Pop Art effect.
    """
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    _, mask = cv2.threshold(gray, 120, 255, cv2.THRESH_BINARY)
    color_bg = cv2.applyColorMap(np.full_like(gray, 120, dtype=np.uint8), cv2.COLORMAP_VIRIDIS)
    masked_img = cv2.bitwise_and(img, img, mask=mask)
    inverted_mask = cv2.bitwise_not(mask)
    background_part = cv2.bitwise_and(color_bg, color_bg, mask=inverted_mask)
    pop_art_img = cv2.add(masked_img, background_part)
    return pop_art_img

def vintage_sepia(img):
    """
    Applies a classic vintage sepia tone effect.
    """
    sepia_kernel = np.array([[0.272, 0.534, 0.131],
                             [0.349, 0.686, 0.168],
                             [0.393, 0.769, 0.189]])
    sepia_img = cv2.transform(img, sepia_kernel)
    sepia_img = np.clip(sepia_img, 0, 255).astype(np.uint8)
    return sepia_img

def detail_enhance(img):
    """
    Enhances details in the image by sharpening.
    """
    return cv2.detailEnhance(img, sigma_s=10, sigma_r=0.15)

def invert_effect(img):
    """
    Inverts the colors of the image (creates a negative).
    """
    return cv2.bitwise_not(img)

def thermal_effect(img):
    """
    Applies a thermal camera-like colormap to the image.
    """
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    return cv2.applyColorMap(gray, cv2.COLORMAP_INFERNO)

def color_splash_effect(img, color_option):
    """
    Converts image to grayscale, but keeps one selected color.
    """
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    gray_3_channel = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)

    if color_option == 'red':
        lower1, upper1 = np.array([0, 70, 50]), np.array([10, 255, 255])
        lower2, upper2 = np.array([170, 70, 50]), np.array([180, 255, 255])
        mask = cv2.inRange(hsv, lower1, upper1) + cv2.inRange(hsv, lower2, upper2)
    elif color_option == 'green':
        mask = cv2.inRange(hsv, np.array([36, 50, 50]), np.array([86, 255, 255]))
    elif color_option == 'blue':
        mask = cv2.inRange(hsv, np.array([90, 50, 50]), np.array([130, 255, 255]))
    else:
        return img

    color_part = cv2.bitwise_and(img, img, mask=mask)
    gray_part = cv2.bitwise_and(gray_3_channel, gray_3_channel, mask=cv2.bitwise_not(mask))
    return cv2.add(color_part, gray_part)

def comic_book_effect(img):
    """
    Applies a comic book style effect using K-Means clustering for color quantization.
    """
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    gray = cv2.medianBlur(gray, 5)
    edges = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 9, 9)
    pixel_vals = img.reshape((-1, 3))
    pixel_vals = np.float32(pixel_vals)
    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 100, 0.85)
    k = 8
    _, labels, centers = cv2.kmeans(pixel_vals, k, None, criteria, 10, cv2.KMEANS_RANDOM_CENTERS)
    centers = np.uint8(centers)
    segmented_data = centers[labels.flatten()]
    color = segmented_data.reshape((img.shape))
    cartoon = cv2.bitwise_and(color, color, mask=edges)
    return cartoon

def detail_cartoon_effect(img):
    """
    Applies a detail-preserving cartoon effect using Canny edges.
    This method keeps more of the original image's texture and structure.
    """
    # 1. Smooth colors while preserving edges
    color_smoothed = cv2.bilateralFilter(img, d=9, sigmaColor=200, sigmaSpace=200)

    # 2. Detect and thicken edges
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    gray_blur = cv2.medianBlur(gray, 3)
    edges = cv2.Canny(gray_blur, 100, 200)
    
    # Invert edges to make them black
    edges_inv = cv2.bitwise_not(edges)

    # Convert the single-channel edge mask to a 3-channel BGR image
    edges_bgr = cv2.cvtColor(edges_inv, cv2.COLOR_GRAY2BGR)

    # 3. Combine the smoothed colors with the black outlines
    detail_cartoon = cv2.bitwise_and(color_smoothed, edges_bgr)
    
    return detail_cartoon

