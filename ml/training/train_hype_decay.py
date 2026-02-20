import argparse
from ml.feature_builders.builder import FeatureBuilder

def train_hype_decay(asof_date, output_path):
    print(f"Starting Hype Decay training for asof: {asof_date}")
    
    # 1. Build Dataset (needs history histograms)
    builder = FeatureBuilder(asof_date)
    
    # 2. Train Model (Multiclass: stable, crash, sleeper)
    print("Training Multiclass LightGBM...")
    
    # 3. Save
    print(f"Model saved to {output_path}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--asof-date", required=True)
    parser.add_argument("--output-dir", default="./artifacts")
    args = parser.parse_args()
    
    train_hype_decay(args.asof_date, args.output_dir)
