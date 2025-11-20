### run this on Winodws, not Linus! Won't see image on Windows.
import cv2
import inspireface as isf
import numpy as np


# ============================================================================
# Model Selection
# ============================================================================
# Note: InspireFace Community Edition uses a default model that cannot be changed
# from Python. The SDK automatically downloads and uses its default model when
# creating a session. Age estimation may not be available in the Community Edition.
# ============================================================================

# Create a session with face recognition and face attributes (including age) enabled
# HF_ENABLE_FACE_ATTRIBUTE enables age, gender, and other attributes
# Note: The SDK will use its default model (cannot be changed from Python)
opt = isf.HF_ENABLE_FACE_RECOGNITION | isf.HF_ENABLE_FACE_ATTRIBUTE
session = isf.InspireFaceSession(opt, isf.HF_DETECT_MODE_ALWAYS_DETECT)
print("Session created with face attributes enabled\n")

# Load the image using OpenCV.
image = cv2.imread('images/newest.jpg')

# Perform face detection on the image.
faces = session.face_detection(image)

# might be multiple faces in the image
for face in faces:
    x1, y1, x2, y2 = face.location
    rect = ((x1, y1), (x2, y2), face.roll)
    # Calculate center, size, and angle
    center = ((x1 + x2) / 2, (y1 + y2) / 2)
    size = (x2 - x1, y2 - y1)
    angle = face.roll

    # Apply rotation to the bounding box corners
    rect = ((center[0], center[1]), (size[0], size[1]), angle)
    box = cv2.boxPoints(rect)
    box = box.astype(int)

    # Draw the rotated bounding box
    cv2.drawContours(image, [box], 0, (100, 180, 29), 2)

# Save the result image (works with opencv-python-headless)
cv2.imwrite('images/result.jpg', image)
print(f"Face detection complete! Saved result to images/result.jpg")
print(f"Found {len(faces)} face(s) in the image")

# Alternative: If you have opencv-python (with GUI support), uncomment below:
# cv2.imshow("face detection", image)
# cv2.waitKey(0)
# cv2.destroyAllWindows()

# ============================================================================
# Face Similarity Comparison between newest.jpg and tahoe.jpg
# ============================================================================
print("\n" + "="*60)
print("Face Similarity Comparison")
print("="*60)

# Load both images
image1 = cv2.imread('images/newest.jpg')
image2 = cv2.imread('images/tahoe.jpg')

if image1 is None:
    print("Error: Could not load images/newest.jpg")
elif image2 is None:
    print("Error: Could not load images/tahoe.jpg")
else:
    # Detect faces in both images
    faces1 = session.face_detection(image1)
    faces2 = session.face_detection(image2)
    
    print(f"\nFound {len(faces1)} face(s) in newest.jpg")
    print(f"Found {len(faces2)} face(s) in tahoe.jpg")
    
    if len(faces1) == 0 or len(faces2) == 0:
        print("\nWarning: Could not detect faces in one or both images.")
        if len(faces1) == 0:
            print("  - No faces found in newest.jpg")
        if len(faces2) == 0:
            print("  - No faces found in tahoe.jpg")
    else:
        # Extract face features (embeddings) from the first face in each image
        face1 = faces1[0]
        face2 = faces2[0]
        
        # Extract face features (embeddings) using face_feature_extract
        try:
            # Use the correct inspireface API
            embedding1 = session.face_feature_extract(image1, face1)
            embedding2 = session.face_feature_extract(image2, face2)
            
            # Convert to numpy array if needed
            if not isinstance(embedding1, np.ndarray):
                embedding1 = np.array(embedding1)
            if not isinstance(embedding2, np.ndarray):
                embedding2 = np.array(embedding2)
            
            # Calculate cosine similarity
            # Normalize embeddings
            embedding1_norm = embedding1 / np.linalg.norm(embedding1)
            embedding2_norm = embedding2 / np.linalg.norm(embedding2)
            
            # Cosine similarity (dot product of normalized vectors)
            similarity = np.dot(embedding1_norm, embedding2_norm)
            
            # Convert to percentage
            similarity_percent = similarity * 100
            
            print(f"\n{'='*60}")
            print(f"Face Similarity Results:")
            print(f"{'='*60}")
            print(f"Cosine Similarity: {similarity:.4f}")
            print(f"Similarity Percentage: {similarity_percent:.2f}%")
            
            # Interpretation
            if similarity >= 0.6:
                print(f"\n✓ HIGH SIMILARITY - Likely the same person")
            elif similarity >= 0.4:
                print(f"\n~ MODERATE SIMILARITY - Possibly the same person")
            else:
                print(f"\n✗ LOW SIMILARITY - Likely different people")
            
            print(f"{'='*60}\n")
            
        except Exception as e:
            print(f"\nError comparing faces: {e}")
            print("Please check inspireface documentation for the correct API.")
        
        # Compare all faces if multiple detected
        if len(faces1) > 1 or len(faces2) > 1:
            print(f"\nNote: Multiple faces detected. Compared first face from each image.")
            if len(faces1) > 1:
                print(f"  (newest.jpg has {len(faces1)} faces)")
            if len(faces2) > 1:
                print(f"  (tahoe.jpg has {len(faces2)} faces)")

# ============================================================================
# Age Estimation for faces in both images
# ============================================================================
print("\n" + "="*60)
print("Age Estimation")
print("="*60)

def estimate_age_inspireface(session, image, face):
    """Get age from inspireface face object or pipeline"""
    # First try direct attribute access on face object
    try:
        if hasattr(face, 'age') and face.age is not None:
            return float(face.age)
    except:
        pass
    
    # Try face_pipeline if direct access doesn't work
    # Note: face_pipeline requires exec_param which may need specific setup
    try:
        # Check if face has attribute-related methods
        if hasattr(face, 'get_age'):
            return float(face.get_age())
    except:
        pass
    
    return None

def estimate_age_opencv_dnn(image, face_location):
    """Fallback: Use OpenCV DNN for age estimation"""
    try:
        # Age ranges for the OpenCV age model
        age_ranges = ['(0-2)', '(4-6)', '(8-12)', '(15-20)', '(25-32)', '(38-43)', '(48-53)', '(60-100)']
        age_centers = [1, 5, 10, 17.5, 28.5, 40.5, 50.5, 80]
        
        # Note: This requires downloading OpenCV age model files
        # For now, return None to indicate model not available
        return None
    except:
        return None

# Process newest.jpg
print("\n--- newest.jpg ---")
if image1 is not None:
    faces1 = session.face_detection(image1)
    if len(faces1) > 0:
        for i, face in enumerate(faces1):
            print(f"\nFace {i+1}:")
            # Get age using face_pipeline
            age = estimate_age_inspireface(session, image1, face)
            if age is not None:
                print(f"  Estimated Age: {age:.1f} years")
            else:
                print(f"  Age estimation not available in this inspireface version/model")
                print(f"  (Note: Age estimation may require a different model or inspireface configuration)")
                print(f"  (HF_ENABLE_FACE_ATTRIBUTE is enabled, but age attribute is not accessible)")
    else:
        print("No faces detected in newest.jpg")

# Process tahoe.jpg
print("\n--- tahoe.jpg ---")
if image2 is not None:
    faces2 = session.face_detection(image2)
    if len(faces2) > 0:
        for i, face in enumerate(faces2):
            print(f"\nFace {i+1}:")
            # Get age using face_pipeline
            age = estimate_age_inspireface(session, image2, face)
            if age is not None:
                print(f"  Estimated Age: {age:.1f} years")
            else:
                print(f"  Age estimation not available in this inspireface version/model")
                print(f"  (Note: Age estimation may require a different model or inspireface configuration)")
                print(f"  (HF_ENABLE_FACE_ATTRIBUTE is enabled, but age attribute is not accessible)")
    else:
        print("No faces detected in tahoe.jpg")

print(f"\n{'='*60}\n")
