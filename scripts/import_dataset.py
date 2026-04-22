"""
CLI tool to import datasets for Tactical HUD Training
"""
import argparse
import os
from training_utils import organize_dataset

def main():
    parser = argparse.ArgumentParser(description="Import dataset for Tactical HUD")
    parser.add_argument("--source", required=True, help="Directory containing class-named subfolders with images")
    parser.add_argument("--name", default="tactical_dataset", help="Name of the organized dataset")
    
    args = parser.parse_args()
    
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    target_path = os.path.join(base_dir, 'data', 'datasets', args.name)
    
    classes = [d for d in os.listdir(args.source) if os.path.isdir(os.path.join(args.source, d))]
    
    print(f"Importing dataset from {args.source}...")
    print(f"Found classes: {classes}")
    
    yaml_path = organize_dataset(args.source, target_path, classes)
    
    print(f"✅ Dataset imported successfully. Configuration: {yaml_path}")
    print(f"You can now trigger training using scripts/train_model.py")

if __name__ == "__main__":
    main()
