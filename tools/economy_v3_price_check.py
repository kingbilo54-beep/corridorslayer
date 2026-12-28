"""Second targeted R7/R8 price check using the same C2 rules and seeds."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import economy_v3_final_validation as validation

validation.FINAL_PRICES.update({7:60000,8:130000})

if __name__=="__main__":
    validation.main()
