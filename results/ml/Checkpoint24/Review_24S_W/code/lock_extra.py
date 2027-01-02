from worker24 import supplements,Path,sys,emit
emit({'models':supplements(Path(sys.argv[1]))})
