"""
Training and Dataset Utilities for Tactical HUD
Handles organization of images into YOLO format and triggers training.
"""
import os
import shutil
from ultralytics import YOLO

def organize_dataset(source_dir, target_dir, classes):
    """
    Organize raw images into YOLOv8 directory structure.
    Expects source_dir to have subfolders named after classes.
    """
    os.makedirs(target_dir, exist_ok=True)
    images_dir = os.path.join(target_dir, 'images')
    labels_dir = os.path.join(target_dir, 'labels')
    
    for split in ['train', 'val']:
        os.makedirs(os.path.join(images_dir, split), exist_ok=True)
        os.makedirs(os.path.join(labels_dir, split), exist_ok=True)
        
    # Create data.yaml
    yaml_content = f"path: {os.path.abspath(target_dir)}\ntrain: images/train\nval: images/val\n\nnc: {len(classes)}\nnames: {classes}"
    with open(os.path.join(target_dir, 'data.yaml'), 'w') as f:
        f.write(yaml_content)
    
    print(f"Dataset structure created at {target_dir}")
    return os.path.join(target_dir, 'data.yaml')

def trigger_training(data_yaml, model_path='yolov8n.pt', epochs=10):
    """
    Trigger YOLOv8 training.
    """
    print(f"Starting training on {data_yaml} with {epochs} epochs...")
    model = YOLO(model_path)
    results = model.train(data=data_yaml, epochs=epochs, imgsz=640)
    print("Training complete.")
    return results

if __name__ == "__main__":
    # Example usage
    pass
