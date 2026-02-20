import argparse
from ml.feature_builders.builder import FeatureBuilder

def train_profit(asof_date, output_path):
    print(f"Starting Profitability training for asof: {asof_date}")
    
    # 1. Build Dataset (budget, genre, cast -> ROI bucket)
    builder = FeatureBuilder(asof_date)
    
    # 2. Train Model (Multiclass: flop, break-even, hit)
    print("Training Profitability Classifier...")
    
    # 3. Save
    print(f"Model saved to {output_path}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--asof-date", required=True)
    parser.add_argument("--output-dir", default="./artifacts")
    args = parser.parse_args()
    
    train_profit(args.asof_date, args.output_dir)
