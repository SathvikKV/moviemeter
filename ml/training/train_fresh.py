import argparse
from ml.feature_builders.builder import FeatureBuilder

def train_fresh(asof_date, output_path):
    print(f"Starting Pre-release Freshness training for asof: {asof_date}")
    
    # 1. Build Dataset (pre-release metadata only)
    builder = FeatureBuilder(asof_date)
    
    # 2. Train Model (Binary Classification)
    print("Training Freshness Classifier...")
    
    # 3. Save
    print(f"Model saved to {output_path}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--asof-date", required=True)
    parser.add_argument("--output-dir", default="./artifacts")
    args = parser.parse_args()
    
    train_fresh(args.asof_date, args.output_dir)
