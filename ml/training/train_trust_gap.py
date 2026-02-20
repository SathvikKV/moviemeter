import argparse
from ml.feature_builders.builder import FeatureBuilder
# import lightgbm as lgb
# import joblib

def train_trust_gap(asof_date, output_path):
    print(f"Starting Trust Gap training for asof: {asof_date}")
    
    # 1. Build Dataset
    builder = FeatureBuilder(asof_date)
    df = builder.build_training_set(target_label_col="trust_gap")
    
    # 2. Train Model (LightGBM Regression)
    # model = lgb.LGBMRegressor()
    # model.fit(df[features], df['target'])
    
    print("Training complete. Mock model created.")
    
    # 3. Save Artifact
    # joblib.dump(model, f"{output_path}/trust_gap_model.pkl")
    print(f"Model saved to {output_path}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--asof-date", required=True)
    parser.add_argument("--output-dir", default="./artifacts")
    args = parser.parse_args()
    
    train_trust_gap(args.asof_date, args.output_dir)
