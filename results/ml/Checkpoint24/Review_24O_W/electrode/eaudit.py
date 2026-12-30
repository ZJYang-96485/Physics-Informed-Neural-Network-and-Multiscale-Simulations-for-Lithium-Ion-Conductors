from pathlib import Path
import sys
from e24 import audit_inputs

if __name__=='__main__':
    audit_inputs(*map(Path,sys.argv[1:]))
