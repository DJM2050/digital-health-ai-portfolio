import argparse
import json
from .installer import install_bundle

def main():
    parser=argparse.ArgumentParser(description="Verify and install a portfolio offline bundle into an empty directory.")
    parser.add_argument("bundle")
    parser.add_argument("target_dir")
    args=parser.parse_args()
    print(json.dumps(install_bundle(args.bundle,args.target_dir),indent=2,ensure_ascii=False))
if __name__=="__main__":main()
