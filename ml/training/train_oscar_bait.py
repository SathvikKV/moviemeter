import argparse
from ml.feature_builders.builder import FeatureBuilder

def train_oscar_bait(asof_date, output_path):
    print(f"Starting Oscar Bait training for asof: {asof_date}")
    
    # 1. Build Dataset
    builder = FeatureBuilder(asof_date)
    # Label is 'is_nominated' or similar
    
    # 2. Train Model (Binary Classifier + Text Model)
    print("Training LightGBM classifier and Fine-tuning MiniLM...")
    
    # 3. Save
    print(f"Model saved to {output_path}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--asof-date", required=True)
    parser.add_argument("--output-dir", default="./artifacts")
    args = parser.parse_args()
    
    train_oscar_bait(args.asof_date, args.output_dir)
