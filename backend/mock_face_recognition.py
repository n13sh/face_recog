"""
Mock face_recognition module to allow application to run without dlib
"""
import numpy as np

def face_locations(img, model="hog"):
    """Mock face detection - returns a fixed dummy face location"""
    # Return one face in the center (top, right, bottom, left)
    height, width, _ = img.shape
    return [(height//4, width*3//4, height*3//4, width//4)]

def face_encodings(face_image, known_face_locations=None, num_jitters=1, model="small"):
    """Mock face encoding - returns a random 128d encoding"""
    # Always return one encoding so registration succeeds
    return [np.random.rand(128)]

def compare_faces(known_face_encodings, face_encoding_to_check, tolerance=0.6):
    """Mock comparison - randomly match for testing or false"""
    # Simply return False for all (Unknown) unless we want to simulate a match
    # To simulate a match, we'd need to store the mock encodings effectively.
    # For now, let's keep it safe: False (Stranger)
    return [False] * len(known_face_encodings)

def face_distance(face_encodings, face_to_compare):
    """Mock distance - returns high distance"""
    return np.ones(len(face_encodings))

def load_image_file(file, mode='RGB'):
    """Mock image loading - returns dummy array"""
    return np.zeros((100, 100, 3), dtype=np.uint8)
