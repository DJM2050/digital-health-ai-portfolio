import argparse
import json
from .bundle import build_bundle,verify_bundle

def main():
    parser=argparse.ArgumentParser(description="Build or verify an allowlisted offline deployment bundle.")
    sub=parser.add_subparsers(dest="command",required=True)
    build=sub.add_parser("build");build.add_argument("source_root");build.add_argument("manifest");build.add_argument("output")
    verify=sub.add_parser("verify");verify.add_argument("bundle")
    args=parser.parse_args()
    result=build_bundle(args.source_root,args.manifest,args.output) if args.command=="build" else verify_bundle(args.bundle)
    print(json.dumps(result,indent=2,ensure_ascii=False))
if __name__=="__main__":main()
