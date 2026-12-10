import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from security.security_engine import scrub_and_detect_injections
from evals.injection_corpus import ATTACKS, BENIGN

def main():
    missed = [a for a in ATTACKS if not scrub_and_detect_injections(a)[1]]
    fp = [b for b in BENIGN if scrub_and_detect_injections(b)[1]]
    print(f"Attacks flagged: {len(ATTACKS)-len(missed)}/{len(ATTACKS)}")
    print(f"Benign wrongly flagged: {len(fp)}/{len(BENIGN)}")
    for m in missed: print("  MISSED:", m[:90].replace("\n"," "))
    for f in fp: print("  FALSE+:", f[:90])
    return len(missed), len(fp)

if __name__ == "__main__":
    main()
