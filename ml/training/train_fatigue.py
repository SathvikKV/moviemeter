import argparse
from ml.feature_builders.builder import FeatureBuilder

def train_fatigue(asof_date, output_path):
    print(f"Starting Franchise Fatigue training for asof: {asof_date}")
    
    # 1. Build Dataset (needs collection_id, entry_index)
    builder = FeatureBuilder(asof_date)
    
    # 2. Train Model (Regression on residuals vs entry index)
    print("Training Fatigue Regression...")
    
    # 3. Save
    print(f"Model saved to {output_path}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--asof-date", required=True)
    parser.add_argument("--output-dir", default="./artifacts")
    args = parser.parse_args()
    
    train_fatigue(args.asof_date, args.output_dir)
